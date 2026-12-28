"""Shared model setup. Imported by every model file, so it always runs before any table is defined."""
from typing import Annotated

from sqlmodel import Field, SQLModel

# Name constraints automatically (like Hibernate does), so Alembic can drop them later.
# Must be set BEFORE any table class is defined: every model imports this file first.
SQLModel.metadata.naming_convention = {
    "ix": "ix_%(column_0_label)s",  # same as the default, so existing index names don't change
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

PrimaryKeyIntIncrement = Annotated[int, Field(default=None, primary_key=True)]
