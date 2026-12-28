
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Locate .env in the DevPilot root directory
ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):

    # Application settings
    app_name: str = "DevPilot"
    environment: str = "development"
    debug: bool = False

    # Database settings
    database_url: str

    # Security settings
    secret_key: str

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
