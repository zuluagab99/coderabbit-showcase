"""Application settings.

Values are read from the environment so nothing secret is hard-coded. In a real
deployment these would come from your secret manager.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env")

    app_name: str = "order-service"
    environment: str = Field(default="development")

    # Directory where uploaded receipts are stored. Kept inside a dedicated
    # folder so we can safely contain user-supplied paths.
    upload_dir: Path = Field(default=Path("./_uploads"))

    # Third-party payment gateway. The token is required in production but
    # optional locally so the app still boots for the demo.
    payment_api_base: str = "https://api.sandbox.payments.example.com"
    payment_api_token: str = Field(default="")
    payment_timeout_seconds: float = 10.0


@lru_cache
def get_settings() -> Settings:
    """Return the application settings loaded from the configured environment.
    
    Returns:
        Settings: The application configuration.
    """
    return Settings()
