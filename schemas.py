from pydantic import BaseModel, Field


class BandRequest(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=1)
    age: int = Field(gt=0)
    sex: str = Field(min_length=1)