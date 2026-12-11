from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


# ----------------------------------------
# AIR QUALITY SENSOR SCHEMA
# ----------------------------------------

class AirQualityReading(BaseModel):

    device_id: str = Field(
        default="AIR-HUMID-001"
    )

    location: str = Field(
        default="Unknown"
    )

    latitude: Optional[float] = None

    longitude: Optional[float] = None

    pm1: Optional[float] = Field(
        default=None,
        ge=0
    )

    pm25: Optional[float] = Field(
        default=None,
        ge=0
    )

    pm10: Optional[float] = Field(
        default=None,
        ge=0
    )

    temperature: Optional[float] = None

    humidity: Optional[float] = Field(
        default=None,
        ge=0,
        le=100
    )

    aqi: Optional[int] = Field(
        default=None,
        ge=0,
        le=500
    )

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "device_id": "AIR-HUMID-001",
                "location": "Hooghly",
                "latitude": 22.90,
                "longitude": 88.39,
                "pm1": 18.0,
                "pm25": 45.0,
                "pm10": 80.0,
                "temperature": 29.0,
                "humidity": 65.0,
                "aqi": 125
            }
        }
    )


# ----------------------------------------
# DEVICE SCHEMA
# ----------------------------------------

class DeviceInfo(BaseModel):

    device_id: str

    device_name: str

    connection_type: str = "BLE"

    is_connected: bool = False

    status: str = "Offline"

    last_connected: Optional[datetime] = None


# ----------------------------------------
# LOCATION SCHEMA
# ----------------------------------------

class LocationInfo(BaseModel):

    location_name: str

    latitude: float = Field(
        ge=-90,
        le=90
    )

    longitude: float = Field(
        ge=-180,
        le=180
    )

    aqi: Optional[int] = Field(
        default=None,
        ge=0,
        le=500
    )


# ----------------------------------------
# HEALTH RECOMMENDATION SCHEMA
# ----------------------------------------

class HealthRecommendation(BaseModel):

    aqi: int = Field(
        ge=0,
        le=500
    )

    category: str

    recommendation: str

    warning_level: str


# ----------------------------------------
# API RESPONSE SCHEMA
# ----------------------------------------

class APIResponse(BaseModel):

    success: bool = True

    message: str

    data: Optional[dict] = None


# ----------------------------------------
# SYSTEM HEALTH SCHEMA
# ----------------------------------------

class SystemHealth(BaseModel):

    application: str = "Air Humid Pro"

    version: str = "1.0.0"

    status: str = "Online"

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )