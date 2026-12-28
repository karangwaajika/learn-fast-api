"""
Practice endpoints from the start of the course (in-memory data, no database).
Kept exactly as they were, just moved out of main.py.
"""
from enum import Enum

from fastapi import APIRouter, HTTPException

from app.schemas.band import BandBaseRequest, BandResponse

router = APIRouter(prefix="/bands", tags=["Bands"])

bands: list[dict] = [
    {"id": 1,"name": "ajika", "age": 23, "sex": "male", "albums": [{"id": 2,"name": "WPointM"}] },
    {"id":2 ,"name": "john", "age": 22, "sex": "female" },
]


class UserSex(Enum):
    MALE = "male"
    FEMALE = "female"


# whenever there is parameter on get method it's a url query
@router.get("")
async def get_bands(sex: UserSex | None = None, has_album: bool = False) -> list[BandBaseRequest]:
    band_list = [BandBaseRequest(**band) for band in bands ]

    if sex:
        band_list= [ band for band in band_list if band.sex == sex.value]
    if has_album:
        band_list = [band for band in band_list if len(band.albums) > 0]

    return band_list


@router.get("/{band_id}")
async def get_band(band_id: int) -> dict:
    band = next((b for b in bands if b["id"] == band_id), None)
    if band is None:
        raise HTTPException(status_code=404, detail="Band not found")
    return band


# use of bult-in Exception
@router.get("/sex/{sex}")
async def get_band_by_sex(sex: UserSex) -> dict:
    band = next((b for b in bands if b["sex"] == sex.value), None)
    if band is None:
        raise HTTPException(status_code=404, detail="Band not found")
    return band


# Normal Post request
@router.post("")
async def create_band(band: BandBaseRequest) -> BandResponse:
    return BandResponse(id=1, **band.model_dump())
