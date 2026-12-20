from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="WHOAMI_",
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: Literal["mock", "jev", "gemini"] = "mock"
    llm_model: str = "mock-decision-1"
    typesafe_api_key: str = ""
    typesafe_base_url: str = "https://api.typesafe.ai"
    gemini_api_key: str = ""
    database_path: Path = Path("../data/whoami.db")
    cache_ttl_days: int = Field(default=30, ge=1)
    min_name_probability: float = Field(default=0.5, ge=0.0, le=1.0)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )


def load_settings() -> Settings:
    return Settings()
