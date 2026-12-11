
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
    ENVIRONMENT: str = "development"

    # Backend configuration
    HOST: str = "127.0.0.1"
    PORT: int = 8000

    # Database configuration
    DATABASE_URL: str = (
        f"sqlite:///{BASE_DIR / 'data' / 'air_humid_pro.db'}"
    )

    # Frontend configuration
    FRONTEND_URL: str = "http://localhost:8501"

    # Hardware Gateway Authentication
    AIRHUMID_GATEWAY_TOKEN: str = ""

    # Sensor configuration
    DEVICE_ID: str = "AIR-HUMID-001"
    DEVICE_NAME: str = "Air Humid Pro Sensor"
    SENSOR_REFRESH_INTERVAL: int = 5

    # Location configuration
    DEFAULT_LOCATION: str = "Hooghly, West Bengal"

    # API configuration
    WEATHER_API_KEY: str = ""
    OPENWEATHER_API_KEY: str = ""
    GOOGLE_MAPS_API_KEY: str = ""

    # AQI configuration
    AQI_STANDARD: str = "CPCB"
    AQICN_API_KEY: str = ""

    # Sensor limits
    TEMPERATURE_MIN: float = -50
    TEMPERATURE_MAX: float = 100
    HUMIDITY_MIN: float = 0
    HUMIDITY_MAX: float = 100

    # Environment configuration
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True
    )


settings = Settings()
