"""
App settings in one place, like application.properties in Spring Boot.

Values are read in this order (later wins):
  1. the defaults below
  2. a .env file in the project root (not committed, see .env.example)
  3. real environment variables, e.g.  $env:LOG_LEVEL="DEBUG"
"""
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# app/core/config.py -> parents[2] = project root (where alembic.ini and app.db live)
BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    app_name: str = "FastAPI Learning Project"
    database_url: str = f"sqlite:///{BASE_DIR / 'app.db'}"
    log_level: str = "INFO"     # DEBUG, INFO, WARNING, ERROR
    show_sql: bool = True       # like spring.jpa.show-sql


settings = Settings()  # created once, imported everywhere: from app.core.config import settings
