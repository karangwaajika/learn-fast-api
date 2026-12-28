"""
User endpoints (Spring: @RestController + @RequestMapping("/user")).

Only HTTP concerns here: path, status code, request/response schemas.
Logic lives in app/services/user_service.py.
"""
from fastapi import APIRouter

from app.core.database import SessionDep
from app.schemas.common import ApiResponse
from app.schemas.user import UserRequest, UserResponse
from app.services import user_service

# prefix: every path below starts with /user. tags: groups these endpoints in /docs
router = APIRouter(prefix="/user", tags=["Users"])


@router.post("", status_code=201)  # POST /user, 201 Created like ResponseEntity.status(HttpStatus.CREATED)
async def create_user(user: UserRequest, session: SessionDep) -> ApiResponse[UserResponse]:
    created = user_service.create_user(session, user)
    # UserResponse.model_validate(user) is where the department loading comes from;
    # ApiResponse.ok wraps it in the agreed format
    return ApiResponse.ok(UserResponse.model_validate(created), "User created")


@router.get("/{user_id}")  # GET /user/{user_id}
async def get_user(user_id: int, session: SessionDep) -> ApiResponse[UserResponse]:
    user = user_service.get_user(session, user_id)
    return ApiResponse.ok(UserResponse.model_validate(user), "User retrieved")
