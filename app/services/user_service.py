"""
User business logic (Spring: @Service).

Works with entities and raises app exceptions; knows nothing about HTTP
(no status codes, no ApiResponse). The router turns results into responses.
"""
import logging

from sqlmodel import Session

from app.core.exceptions import NotFoundException
from app.models import User
from app.schemas.user import UserRequest
from app.services import department_service

logger = logging.getLogger(__name__)


def get_user(session: Session, user_id: int) -> User:
    # %s placeholders, not an f-string: the message is only built if this level is enabled
    # (same as SLF4J's log.info("Fetching user id={}", userId))
    logger.info("Fetching user id=%s", user_id)
    user = session.get(User, user_id)

    if user is None:
        logger.warning("User id=%s not found", user_id)
        raise NotFoundException("User", user_id)

    logger.debug("Found user id=%s email=%s", user.id, user.email)  # hidden at INFO level
    return user


def create_user(session: Session, data: UserRequest) -> User:
    # Check the department exists first: SQLite does not enforce foreign keys by default,
    # so without this a user could point to a department that doesn't exist.
    # Reuses the department service: raises NotFoundException if it doesn't exist.
    if data.department_id is not None:
        department_service.get_department(session, data.department_id)

    user = User.model_validate(data) # it's just mapping each field with value so depart_id = mapped to be stored in DB
    session.add(user)                # at this point the department object isn't loaded yet
    session.commit()
    session.refresh(user)
    logger.info("Created user id=%s", user.id)
    # The router does UserResponse.model_validate(user), which reads user.department
    # (lazy-loaded, session is still open).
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
    return user
