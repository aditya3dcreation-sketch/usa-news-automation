"""Application configuration loaded from environment variables.

Values come from (highest priority first):
1. Real environment variables
2. A local ``.env`` file (git-ignored; copy ``.env.example`` to start)
3. The safe defaults defined below

API keys are ``SecretStr`` so they are masked in logs, reprs and tracebacks.
No key has a default value: never hardcode secrets in this file.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---------------------------------------------------------
    app_name: str = "USA News Automation"
    environment: Literal["development", "test", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    data_dir: Path = Path("data")

    # --- Database (SQLite only for now) -------------------------------------
    database_url: str = "sqlite:///data/app.db"

    # --- API server ----------------------------------------------------------
    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)

    # --- Free-tier visual providers (optional until stage 5 is built) -------
    pexels_api_key: SecretStr | None = None
    pixabay_api_key: SecretStr | None = None

    # --- Local LLM (Ollama) — no paid API -----------------------------------
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"

    # --- Local TTS (Piper) ---------------------------------------------------
    piper_voice: str = "en_US-lessac-medium"

    # --- Approval dashboard & publishing ------------------------------------
    dashboard_admin_token: SecretStr | None = None
    youtube_client_secrets_file: Path | None = None
    # Publishing is OFF by default. Even when true, only jobs a human has
    # approved can ever be published. There is no automatic publishing.
    publishing_enabled: bool = False

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper_log_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

    @field_validator("database_url")
    @classmethod
    def _require_sqlite(cls, value: str) -> str:
        if not value.startswith("sqlite://"):
            raise ValueError("Only SQLite is supported: DATABASE_URL must start with 'sqlite://'")
        return value

    @field_validator(
        "pexels_api_key",
        "pixabay_api_key",
        "dashboard_admin_token",
        "youtube_client_secrets_file",
        mode="before",
    )
    @classmethod
    def _blank_is_none(cls, value: object) -> object:
        # An empty line like ``PEXELS_API_KEY=`` in .env means "not set".
        if isinstance(value, str) and not value.strip():
            return None
        return value


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings (cached). Call ``get_settings.cache_clear()`` in tests."""
    return Settings()
