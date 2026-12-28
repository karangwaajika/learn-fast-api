from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.base import PrimaryKeyIntIncrement

# user.py imports this file and this file needs User: importing it for real would be a
# circular import. TYPE_CHECKING is False when the app runs, True for the IDE/type checker,
# so the import is only used for type hints. The quoted "User" below is resolved later by name.
if TYPE_CHECKING:
    from app.models.user import User


class Department(SQLModel, table=True):
    id: PrimaryKeyIntIncrement
    name: str = Field(unique=True, min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=100)

    # ONE department -> MANY users. Python-only attribute, no column in the DB.
    # Like JPA: @OneToMany(mappedBy = "department")
    # "User" is in quotes because the User class is defined in another file (see TYPE_CHECKING above).
    users: list["User"] = Relationship(back_populates="department")
