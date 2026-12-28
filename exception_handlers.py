"""
All exception handlers in one place, like a Spring @ControllerAdvice class.

This file does NOT import `app` from main.py (that would be a circular import:
main imports this file, this file imports main). Instead, main.py passes its
`app` in by calling register_exception_handlers(app).
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from custom_exception import AppException


# Like @ExceptionHandler(AppException.class): catches AppException and every subclass
# (NotFoundException, ...). Plain function, no decorator: it's registered below.
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},  # same shape as HTTPException, so clients see one format
    )


def register_exception_handlers(app: FastAPI) -> None:
    # Same as writing @app.exception_handler(AppException) above the function
    app.add_exception_handler(AppException, app_exception_handler)
    # add new handlers here, e.g.:
    # app.add_exception_handler(SomeOtherException, some_other_handler)
