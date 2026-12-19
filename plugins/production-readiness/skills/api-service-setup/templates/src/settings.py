"""Typed settings loaded from environment variables (and .env in development)."""

from functools import lru_cache
from typing import Annotated, Any

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    app_name: str = "my-service"
    environment: str = "development"
    log_level: str = "INFO"
    # NoDecode: read CORS_ORIGINS=https://a.com,https://b.com as plain text instead of JSON
    cors_origins: Annotated[list[str], NoDecode] = []
    database_url: str = "sqlite:///app.db"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_origins(cls, value: Any) -> Any:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
