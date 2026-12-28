from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine

from app.core.config import settings

engine = create_engine(
    settings.database_url,
    # SQL printing is controlled in logging_config.py (logger "sqlalchemy.engine").
    # echo=True here would print every SQL statement twice once logging is configured.
    connect_args={"check_same_thread": False},  # SQLite only, needed for FastAPI's threads
)


def get_session():
    with Session(engine) as session:
        yield session


# Inject with `session: SessionDep` in any endpoint (like @Autowired / constructor injection)
SessionDep = Annotated[Session, Depends(get_session)]
