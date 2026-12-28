from typing import TYPE_CHECKING, Optional

from sqlmodel import Field, Relationship, SQLModel

from app.models.base import PrimaryKeyIntIncrement

# Same trick as in department.py: import only for type hints, avoids a circular import
if TYPE_CHECKING:
    from app.models.department import Department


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
    # Optional["Department"] (quoted name) because Department lives in another file.
    department: Optional["Department"] = Relationship(back_populates="users")
