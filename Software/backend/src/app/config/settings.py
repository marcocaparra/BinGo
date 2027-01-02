from functools import lru_cache
from typing import Annotated

from pydantic import Field, StringConstraints
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    api_prefix: str = "/v1"
    api_title: str = "BinGo Backend V1"
    database_url: str = "sqlite+pysqlite:///:memory:"
    jwt_secret: Annotated[str, StringConstraints(strip_whitespace=True, min_length=32)] = Field(repr=False)
    jwt_algorithm: str = "HS256"
    token_ttl_minutes: int = 30

    model_config = SettingsConfigDict(
        env_prefix="BINGO_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

