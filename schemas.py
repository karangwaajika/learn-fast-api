from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator
from enum import Enum


NonEmptyStr = Annotated[str, Field(min_length=1)]

class UserSex(Enum):
    MALE = "Male"
    FEMALE = "Female"

class BandBaseRequest(BaseModel):
    name: NonEmptyStr
    age: int = Field(gt=0)
    sex: UserSex
    albums: list[Album] = []

    @field_validator("sex", mode="before")
    @classmethod
    def title_case_sex(cls, value):
        print("validator got:", repr(value), type(value))
        if isinstance(value, str):
            return value.title()
        return value

class BandResponse(BandBaseRequest):
    id: int = Field(gt=0)


class Album(BaseModel):
    id: int = Field(gt=0)
    name: NonEmptyStr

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
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    address: str

class DepartmentWithUsersResponse(DepartmentResponse):
    # inherits id, name, description (+ from_attributes) from DepartmentResponse
    users: list[UserSummary] = []