"""
backend/app/core/config.py

Backend Application Settings.
"""

from pathlib import Path
from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Traffic Optimizer API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///./traffic_optimizer.db"

    model_config = ConfigDict(case_sensitive=True)


settings = Settings()
