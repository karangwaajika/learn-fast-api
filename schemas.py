from typing import Annotated

from pydantic import BaseModel, Field, field_validator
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

class UserResponse(BaseModel):
    name: NonEmptyStr
    email: str = Field(unique=True, index=True)
    address: str = Field(min_length=1, max_length=100)


class DepartmentRequest(BaseModel):
    name: NonEmptyStr
    description: str = Field(min_length=1, max_length=100)

class DepartmentResponse(DepartmentRequest):
    id: int = Field(gt=0)