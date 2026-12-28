"""
Import EVERY model here.

- Alembic does `from app import models` and compares SQLModel.metadata with the DB:
  a model not imported here is invisible to `alembic revision --autogenerate`.
- Relationships use class names ("User", "Department"): both classes must be loaded
  before the first query, which importing them here guarantees.

New table? Create app/models/<name>.py, then add one import line below.
"""
from app.models.base import PrimaryKeyIntIncrement
from app.models.department import Department
from app.models.user import User

__all__ = ["PrimaryKeyIntIncrement", "Department", "User"]
