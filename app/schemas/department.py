from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import NonEmptyStr


class DepartmentRequest(BaseModel):
    name: NonEmptyStr
    description: str = Field(min_length=1, max_length=100)


class DepartmentResponse(DepartmentRequest):
    # needed so UserResponse can build its nested `department` from the Department entity
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(gt=0)


class UserSummary(BaseModel):
    # A user as shown INSIDE a department: no `department` field,
    # so department -> users -> department ... can't loop.
    # Same idea as @JsonIgnoreProperties("department") in Spring.
    # if we use a dto that has department it will lead to infinite recursion. got it kbs
    #
    # Lives in this file (not schemas/user.py) on purpose: schemas/user.py imports
    # DepartmentResponse from here, so importing back from user.py would be circular.
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    address: str


class DepartmentWithUsersResponse(DepartmentResponse):
    # inherits id, name, description (+ from_attributes) from DepartmentResponse
    users: list[UserSummary] = []
