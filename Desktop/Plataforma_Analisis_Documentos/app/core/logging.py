import logging
import sys
from typing import Any

from app.core.config import get_settings

settings = get_settings()


def setup_logging(name: str) -> logging.Logger:
    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(logging.DEBUG if settings.debug else logging.INFO)

        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(logging.DEBUG if settings.debug else logging.INFO)

        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)

        logger.addHandler(handler)

    return logger


def log_request(logger: logging.Logger, method: str, path: str, user_id: int | None = None) -> None:
    logger.info(f"{method} {path} | user_id={user_id}")


def log_error(logger: logging.Logger, error: Exception, context: dict[str, Any] | None = None) -> None:
    logger.exception(f"Error: {type(error).__name__}: {error}", extra=context or {})