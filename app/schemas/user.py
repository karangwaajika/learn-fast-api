from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import NonEmptyStr
from app.schemas.department import DepartmentResponse


class UserRequest(BaseModel):
    name: NonEmptyStr
    email: str = Field(unique=True, index=True)
    address: str = Field(min_length=1, max_length=100)
    # Client sends just the id of the department (not a whole department object)
    department_id: int | None = None


class UserResponse(BaseModel):
    # from_attributes: build this DTO by reading attributes from the User entity,
    # including the `department` relationship (model_dump() would skip it)
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(gt=0)
    name: NonEmptyStr
    email: str = Field(unique=True, index=True)
    address: str = Field(min_length=1, max_length=100)
    department: DepartmentResponse | None = None
