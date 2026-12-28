from enum import Enum

from pydantic import BaseModel, Field, field_validator

from app.schemas.common import NonEmptyStr


class UserSex(Enum):
    MALE = "Male"
    FEMALE = "Female"


class Album(BaseModel):
    id: int = Field(gt=0)
    name: NonEmptyStr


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
