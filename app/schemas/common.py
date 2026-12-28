"""
One response format for every endpoint, agreed with the frontend team.

Success:                              Error:
{                                     {
  "success": true,                      "success": false,
  "message": "User retrieved",          "message": "Validation failed",
  "data": { ...the payload... },        "data": null,
  "errors": null                        "errors": [{"field": "email", "message": "Field required"}]
}                                     }

Like a generic ApiResponse<T> wrapper class in Spring:
  public ResponseEntity<ApiResponse<UserDto>> getUser(...) { return ok(ApiResponse.success(dto)); }
"""
from typing import Annotated, Any

from pydantic import BaseModel, Field

# Reusable field type shared by all schemas
NonEmptyStr = Annotated[str, Field(min_length=1)]


class ErrorDetail(BaseModel):
    field: str | None = None  # which input was wrong (None when the error isn't about one field)
    message: str


# [T] makes it generic, like ApiResponse<T> in Java:
# ApiResponse[UserResponse] means "data" holds a UserResponse.
class ApiResponse[T](BaseModel):
    success: bool
    message: str
    data: T | None = None
    errors: list[ErrorDetail] | None = None

    @classmethod
    def ok(cls, data: Any = None, message: str = "Success") -> "ApiResponse":
        return cls(success=True, message=message, data=data)

    @classmethod
    def fail(cls, message: str, errors: list[ErrorDetail] | None = None) -> "ApiResponse":
        return cls(success=False, message=message, errors=errors)
