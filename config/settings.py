
import os

from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from project root
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    """Central configuration for Air Humid Pro."""

    # Application
    APP_NAME: str = "Air Humid Pro"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # API server
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    FRONTEND_URL: str = "http://localhost:8501"

    # Database
    DATABASE_URL: str = (
        f"sqlite:///{(BASE_DIR / 'data' / 'air_humid_pro.db').as_posix()}"
    )

    # External APIs
    GOOGLE_MAPS_API_KEY: str = ""
    OPENWEATHERMAP_API_KEY: str = ""
    AQICN_API_KEY: str = ""

    # Bluetooth
    BLUETOOTH_DEVICE_NAME: str = "AIR-HUMID"
    BLUETOOTH_DEVICE_ADDRESS: str = ""
    BLUETOOTH_SCAN_TIMEOUT: float = 10.0
    BLUETOOTH_CONNECTION_TIMEOUT: float = 20.0

    # Device
    DEVICE_ID: str = "AIR-HUMID-001"
    DEVICE_NAME: str = "Air Humid Pro Sensor"

    # Sensor configuration
    TEMPERATURE_MIN: float = -50.0
    TEMPERATURE_MAX: float = 100.0

    HUMIDITY_MIN: float = 0.0
    HUMIDITY_MAX: float = 100.0

    # Data processing
    DEFAULT_TIMEZONE: str = "Asia/Kolkata"
    DATA_REFRESH_INTERVAL: int = 5

    # File locations
    DATA_DIR: Path = BASE_DIR / "data"
    SAMPLE_DATA_DIR: Path = BASE_DIR / "data" / "sample"
    EXPORT_DIR: Path = BASE_DIR / "data" / "exports"

    # Reports
    DEFAULT_EXPORT_FORMAT: str = "xlsx"
    MAX_PDF_RECORDS: int = 100

    # Logging
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()


settings = get_settings()


def create_required_directories():
    """Create required application directories."""

    directories = [
        settings.DATA_DIR,
        settings.SAMPLE_DATA_DIR,
        settings.EXPORT_DIR,
    ]

    for directory in directories:
        Path(directory).mkdir(
            parents=True,
            exist_ok=True,
        )


def get_database_url() -> str:
    return settings.DATABASE_URL


def get_google_maps_api_key() -> str:
    return settings.GOOGLE_MAPS_API_KEY


def get_export_directory() -> Path:
    create_required_directories()
    return Path(settings.EXPORT_DIR)


def get_application_information() -> dict:
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
        "database": (
            "SQLite"
            if settings.DATABASE_URL.startswith("sqlite")
            else "External database"
        ),
    }
