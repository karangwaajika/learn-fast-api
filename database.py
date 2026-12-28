from pathlib import Path

from sqlmodel import SQLModel, Session, create_engine

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = f"sqlite:///{BASE_DIR / 'app.db'}"

engine = create_engine(
    DATABASE_URL,
    # SQL printing is now controlled in logging_config.py (logger "sqlalchemy.engine").
    # echo=True here would print every SQL statement twice once logging is configured.
    connect_args={"check_same_thread": False},  # SQLite only, needed for FastAPI's threads
)

def get_session():
    with Session(engine) as session:
        yield session