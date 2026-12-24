import datetime

from sqlmodel import Field, Relationship, SQLModel
from typing import Annotated

# Name constraints automatically (like Hibernate does), so Alembic can drop them later.
# Must be set BEFORE the table classes below are defined.
SQLModel.metadata.naming_convention = {
    "ix": "ix_%(column_0_label)s",  # same as the default, so existing index names don't change
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

PrimaryKeyIntIncrement = Annotated[int, Field(default=None, primary_key=True)]

class Department(SQLModel, table=True):
    id: PrimaryKeyIntIncrement
    name: str = Field(unique=True, min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=100)

    # ONE department -> MANY users. Python-only attribute, no column in the DB.
    # Like JPA: @OneToMany(mappedBy = "department")
    # "User" is in quotes because the User class is defined further down. without it will raise nameError
    users: list["User"] = Relationship(back_populates="department")

class User(SQLModel, table=True):
    id: PrimaryKeyIntIncrement # none tell to let DB generate id, primary true= automatic
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(unique=True, index=True)
    address: str = Field(min_length=1, max_length=100)

    # The real DB column: user.department_id REFERENCES department(id).
    # Like JPA: @JoinColumn(name = "department_id")
    # Nullable for now: the 2 existing users have no department yet.
    department_id: int | None = Field(default=None, foreign_key="department.id", index=True)

    # MANY users -> ONE department. Python-only attribute, loaded from department_id.
    # Like JPA: @ManyToOne
    department: Department | None = Relationship(back_populates="users")