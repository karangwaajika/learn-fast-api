"""
All exception handlers in one place, like a Spring @ControllerAdvice class.

This file does NOT import `app` from main.py (that would be a circular import:
main imports this file, this file imports main). Instead, main.py passes its
`app` in by calling register_exception_handlers(app).

Every handler returns the same ApiResponse shape (see app/schemas/common.py):
{"success": false, "message": ..., "data": null, "errors": [...] or null}

Which handler runs? FastAPI picks the MOST SPECIFIC class that matches the
exception (like Spring), not the first one registered. E.g. a duplicate email
raises IntegrityError, a subclass of SQLAlchemyError, so the IntegrityError
handler wins.
"""
import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppException
from app.schemas.common import ApiResponse, ErrorDetail

logger = logging.getLogger(__name__)


# Every handler below goes through this, so ALL errors share the ApiResponse format.
# Changing the error format later = changing this one function.
def error_response(status_code: int, message: str, errors: list[ErrorDetail] | None = None) -> JSONResponse:
    body = ApiResponse.fail(message=message, errors=errors)
    return JSONResponse(status_code=status_code, content=body.model_dump(mode="json"))


# 1. Our own business errors (NotFoundException, ...): status and message come from the exception
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return error_response(exc.status_code, exc.message)


# 2. HTTP errors: HTTPException raised in endpoints, plus the ones FastAPI raises itself
#    (404 unknown URL, 405 wrong method). Registered on Starlette's HTTPException,
#    the parent of fastapi.HTTPException, so it catches both.
async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    response = error_response(exc.status_code, str(exc.detail))
    if exc.headers:  # e.g. 401 responses carry a WWW-Authenticate header
        response.headers.update(exc.headers)
    return response


# 3. Invalid request body / path / query (wrong type, missing field, too short...)
#    Like Spring's MethodArgumentNotValidException. Keeps the list of errors so the client
#    knows which field is wrong.
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    # Pydantic gives e.g. {"loc": ("body", "email"), "msg": "Field required", ...}
    # -> we turn it into {"field": "email", "message": "Field required"}
    errors = [
        ErrorDetail(
            field=".".join(str(part) for part in err["loc"][1:]) or str(err["loc"][0]),  # drop "body"/"path"/"query"
            message=err["msg"],
        )
        for err in exc.errors()
    ]
    return error_response(status.HTTP_422_UNPROCESSABLE_CONTENT, "Validation failed", errors)


# 4. Database constraint broken: duplicate unique value (email), bad foreign key, NOT NULL...
#    Like Spring's DataIntegrityViolationException. The real DB message stays in the server log:
#    it contains SQL and table names the client shouldn't see.
async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    logger.warning("Integrity error on %s %s: %s", request.method, request.url.path, exc.orig)
    return error_response(status.HTTP_409_CONFLICT, "Request conflicts with existing data")


# 5. Any other database problem (DB unreachable, bad SQL, locked table...)
async def database_error_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    logger.exception("Database error on %s %s", request.method, request.url.path)
    return error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, "A database error occurred")


# 6. Safety net: any exception nobody else handled (a bug). Generic message for the client,
#    full traceback in the server log via logger.exception.
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal server error")


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(SQLAlchemyError, database_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
