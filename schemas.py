from pydantic import BaseModel, Field
from enum import Enum

class UserSex(Enum):
    MALE = "male"
    FEMALE = "female"

class BandBaseRequest(BaseModel):
    name: str = Field(min_length=1)
    age: int = Field(gt=0)
    sex: UserSex = Field(min_length=1, default=UserSex.MALE)
    albums: list[Album] = []

class BandResponse(BandBaseRequest):
    id: int = Field(gt=0)


class Album(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=1)