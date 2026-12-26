from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/core/config.py -> parents[3] is the DevPilot/ root folder
ENV_FILE = Path(__file__).resolve().parents[3]/".env"

class Settings(BaseSettings):
    app_name: str = "DevPilot"
    environment: str = "development"
    debug:bool = False

    model_config = SettingsConfigDict(
        env_file = ENV_FILE,
        env_file_encoding = "utf-8",
        extra = "ignore"
)

settings = Settings()