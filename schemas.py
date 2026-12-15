from pydantic import BaseModel, Field

class BandBaseRequest(BaseModel):
    name: str = Field(min_length=1)
    age: int = Field(gt=0)
    sex: str = Field(min_length=1, default="M")
    albums: list[Album] = []

class BandResponse(BandBaseRequest):
    id: int = Field(gt=0)


class Album(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=1)