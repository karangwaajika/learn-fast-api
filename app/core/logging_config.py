"""
App-wide logging setup, like logback.xml / logging.level.* in Spring Boot.

Without this, Python only prints WARNING and above, so logger.info(...) would show nothing.
Call setup_logging() once, at startup (app/main.py does it).
Levels come from app/core/config.py (LOG_LEVEL, SHOW_SQL in .env).
"""
import logging

from app.core.config import settings


def setup_logging() -> None:
    logging.basicConfig(
        level=settings.log_level.upper(),  # like logging.level.root=INFO
        format="%(asctime)s %(levelname)-7s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    # SQL statements, like spring.jpa.show-sql=true.
    # (Replaces echo=True in database.py, which would print every SQL line twice
    # now that logging is configured.)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO if settings.show_sql else logging.WARNING)
