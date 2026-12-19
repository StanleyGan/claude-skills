"""All tunable settings, read from environment variables with safe defaults.

Import from here everywhere; never hardcode these values in business logic.
"""

import os


def _int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


def _bool(name: str, default: bool) -> bool:
    return os.environ.get(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
DEBUG = _bool("DEBUG", False)

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///app.db")
MAX_RETRIES = _int("MAX_RETRIES", 3)
REQUEST_TIMEOUT_SECONDS = _int("REQUEST_TIMEOUT_SECONDS", 30)
PAGE_SIZE = _int("PAGE_SIZE", 50)
