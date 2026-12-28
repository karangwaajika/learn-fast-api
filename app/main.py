"""
Application entry point (Spring: the @SpringBootApplication class).

Only wiring here: logging, the app object, exception handlers, routers.
Endpoints live in app/routers/, logic in app/services/.

Run from the project root:
    fastapi dev app/main.py          (or: uvicorn app.main:app --reload)
Schema is managed by Alembic: run `alembic upgrade head` before starting the app.
"""
from fastapi import FastAPI

from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging_config import setup_logging
from app.routers import bands, departments, home, users

setup_logging()  # configure logging once, before anything logs

app = FastAPI(title=settings.app_name)
register_exception_handlers(app)  # handlers live in app/core/exception_handlers.py

# No component scanning in FastAPI: every router is registered explicitly
app.include_router(home.router)
app.include_router(bands.router)
app.include_router(users.router)
app.include_router(departments.router)
