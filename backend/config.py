import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):

    # Application information
    APP_NAME: str = "Air Humid Pro"

    APP_VERSION: str = "1.0.0"

    APP_DESCRIPTION: str = (
        "Intelligent IoT-Based Air Quality and "
        "Humidity Monitoring System"
    )

    DEBUG: bool = True

    # Backend configuration
    HOST: str = "127.0.0.1"

    PORT: int = 8000

    # Database configuration
    DATABASE_URL: str = (
        f"sqlite:///{BASE_DIR / 'data' / 'air_humid_pro.db'}"
    )

    # Frontend configuration
    FRONTEND_URL: str = "http://localhost:8501"

    # Sensor configuration
    DEVICE_ID: str = "AIR-HUMID-001"

    SENSOR_REFRESH_INTERVAL: int = 5

    # Location configuration
    DEFAULT_LOCATION: str = "Hooghly, West Bengal"

    # API configuration
    WEATHER_API_KEY: str = ""

    GOOGLE_MAPS_API_KEY: str = ""

    # AQI configuration
    AQI_STANDARD: str = "CPCB"

    # Environment configuration
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()