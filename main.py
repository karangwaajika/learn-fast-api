import logging

from fastapi import FastAPI, HTTPException, Depends
from enum import Enum
from sqlmodel import Session, select
from typing import Annotated

from api_response import ApiResponse
from custom_exception import NotFoundException
from database import get_session
from exception_handlers import register_exception_handlers
from logging_config import setup_logging
from models import User, Department

from schemas import BandBaseRequest, BandResponse, UserRequest, UserResponse, DepartmentResponse, DepartmentRequest, DepartmentWithUsersResponse

setup_logging()  # configure logging once, before anything logs
# One logger per file, named after the module ("main"),
# like LoggerFactory.getLogger(MyController.class) or Lombok's @Slf4j
logger = logging.getLogger(__name__)

# Schema is managed by Alembic: run `alembic upgrade head` before starting the app
app = FastAPI()
register_exception_handlers(app)  # handlers live in exception_handlers.py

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

@app.post("/user", status_code=201)  # 201 Created, like ResponseEntity.status(HttpStatus.CREATED)
async def create_user(user: UserRequest, session: SessionDep) -> ApiResponse[UserResponse]:
    # Check the department exists first: SQLite does not enforce foreign keys by default,
    # so without this a user could point to a department that doesn't exist.
    if user.department_id is not None and session.get(Department, user.department_id) is None:
        raise HTTPException(status_code=404, detail="Department not found")

    user = User.model_validate(user) # it's just mapping each field with value so depart_id = mapped to be stored in DB
    session.add(user)                # at this point the department object isn't loaded yet
    session.commit()
    session.refresh(user)
    # model_validate reads user.department (lazy-loaded, session is still open);
    """UserResponse(**user.model_dump()) would lose it, as relationships aren't dumped: meaning model_dump
    

model_dump(): "give me your fields"

model_dump() turns the User into a dict, but only from what Pydantic counts as fields. SQLModel splits the class attributes into two groups:

class User(SQLModel, table=True):
    id: ...                # ┐
    name: ...              # │ Pydantic fields (DB columns)
    email: ...             # │ → included in model_dump()
    address: ...           # │
    department_id: ...     # ┘
    department: ... = Relationship(...)   # NOT a Pydantic field: SQLModel keeps
                                          # relationships separately for SQLAlchemy

So model_dump() never includes department.
    """

    # UserResponse.model_validate(user) is where the department loading comes from;
    # ApiResponse.ok wraps it in the agreed format
    return ApiResponse.ok(UserResponse.model_validate(user), "User created")


@app.post("/department", status_code=201)
async def create_department(department: DepartmentRequest, session: SessionDep) -> ApiResponse[DepartmentResponse]:
    department  = Department.model_validate(department)
    session.add(department)
    session.commit()
    session.refresh(department)
    return ApiResponse.ok(DepartmentResponse(**department.model_dump()), "Department created")


@app.get("/user/{user_id}")
async def get_user(user_id: int, session: SessionDep) -> ApiResponse[UserResponse]:
    # %s placeholders, not an f-string: the message is only built if this level is enabled
    # (same as SLF4J's log.info("Fetching user id={}", userId))
    logger.info("Fetching user id=%s", user_id)
    user = session.get(User, user_id)

    if user is None:
        logger.warning("User id=%s not found", user_id)
        # raise HTTPException(status_code=404, detail="User not found")
        raise NotFoundException("User", user_id)

    logger.debug("Found user id=%s email=%s", user.id, user.email)  # hidden at INFO level
    return ApiResponse.ok(UserResponse.model_validate(user), "User retrieved")


@app.get("/department/{department_id}")
async def get_department(department_id: int, session: SessionDep) -> ApiResponse[DepartmentWithUsersResponse]:
    department = session.get(Department, department_id)

    if department is None:
        raise HTTPException(status_code=404, detail="Department not found")
    # model_validate reads department.users -> lazy SELECT * FROM user WHERE department_id = ?
    # each user is turned into a UserSummary (no department inside, so no loop)
    return ApiResponse.ok(DepartmentWithUsersResponse.model_validate(department), "Department retrieved")

