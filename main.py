from fastapi import FastAPI, HTTPException, Depends
from enum import Enum
from sqlmodel import Session, select
from typing import Annotated

from database import get_session
from models import User, Department

from schemas import BandBaseRequest, BandResponse, UserRequest, UserResponse, DepartmentResponse, DepartmentRequest

# Schema is managed by Alembic: run `alembic upgrade head` before starting the app
app = FastAPI()

SessionDep = Annotated[Session, Depends(get_session)] # create dependency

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

# whenever there is parameter on get method it's a url query
@app.get("/bands")
async def get_bands(sex: UserSex | None = None, has_album: bool = False) -> list[BandBaseRequest]:
    band_list = [BandBaseRequest(**band) for band in bands ]

    if sex:
        band_list= [ band for band in band_list if band.sex == sex.value]
    if has_album:
        band_list = [band for band in band_list if len(band.albums) > 0]

    return band_list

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

# Normal Post request
@app.post("/bands")
async def create_band(band: BandBaseRequest) -> BandResponse:
    return BandResponse(id=1, **band.model_dump())

@app.post("/user")
async def create_user(user: UserRequest, session: SessionDep) -> UserResponse:
    user = User.model_validate(user)
    session.add(user)
    session.commit()
    session.refresh(user)
    return UserResponse(**user.model_dump())


@app.post("/department")
async def create_department(department: DepartmentRequest, session: SessionDep) -> DepartmentResponse:
    department  = Department.model_validate(department)
    session.add(department)
    session.commit()
    session.refresh(department)
    return DepartmentResponse(**department.model_dump())




