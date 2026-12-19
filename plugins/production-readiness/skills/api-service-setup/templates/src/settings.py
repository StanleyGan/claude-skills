"""Typed settings loaded from environment variables (and .env in development)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    app_name: str = "my-service"
    environment: str = "development"
    log_level: str = "INFO"
    cors_origins: list[str] = []
    database_url: str = "sqlite:///app.db"


@lru_cache
def get_settings() -> Settings:
    return Settings()
