"""
App-wide logging setup, like logback.xml / logging.level.* in Spring Boot.

Without this, Python only prints WARNING and above, so logger.info(...) would show nothing.
Call setup_logging() once, at startup (main.py does it).
"""
import logging


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,  # like logging.level.root=INFO
        format="%(asctime)s %(levelname)-7s [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    # SQL statements, like spring.jpa.show-sql=true.
    # Set to logging.WARNING to hide them. (Replaces echo=True in database.py,
    # which would print every SQL line twice now that logging is configured.)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)
