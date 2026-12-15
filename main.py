from fastapi import FastAPI, HTTPException
from enum import Enum

from schemas import BandRequest

app = FastAPI()

bands: list[dict] = [
    {"id": 1,"name": "ajika", "age": 23, "sex": "male", "albums": [{"id": 2,"name": "WPointM"}] },
    {"id":2 ,"name": "john", "age": 22, "sex": "female" },
]

class UserSex(Enum):
    MALE = "male"
    FEMALE = "female"

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

@app.get("/bands")
async def get_bands() -> list[BandRequest]:
    return [BandRequest(**band) for band in bands]

@app.get("/bands/{band_id}")
async def get_band(band_id: int) -> dict:
    band = next((b for b in bands if b["id"] == band_id), None)
    if band is None:
        raise HTTPException(status_code=404, detail="Band not found")
    return band

# use of bult-in Exception
@app.get("/bands/sex/{sex}")
async def get_band_by_sex(sex: UserSex) -> dict:
    band = next((b for b in bands if b["sex"] == sex.value), None)
    if band is None:
        raise HTTPException(status_code=404, detail="Band not found")
    return band



