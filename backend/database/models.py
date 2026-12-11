
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Index
)

from sqlalchemy.orm import relationship

from backend.database.database import Base


def utc_now():
    return datetime.now(timezone.utc)


# ======================================
# 1. SENSOR READINGS TABLE
# ======================================

class SensorReading(Base):

    __tablename__ = "sensor_readings"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    device_id = Column(
        String(100),
        ForeignKey("devices.device_id"),
        nullable=True,
        index=True
    )

    location = Column(
        String(200),
        nullable=True
    )

    latitude = Column(Float, nullable=True)

    longitude = Column(Float, nullable=True)

    pm1 = Column(Float, nullable=True)

    pm25 = Column(Float, nullable=True)

    pm10 = Column(Float, nullable=True)

    temperature = Column(Float, nullable=True)

    humidity = Column(Float, nullable=True)

    aqi = Column(Integer, nullable=True)

    source = Column(
        String(30),
        default="hardware"
    )

    timestamp = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
        index=True
    )

    device = relationship(
        "Device",
        back_populates="readings"
    )


Index(
    "ix_sensor_device_timestamp",
    SensorReading.device_id,
    SensorReading.timestamp
)


# ======================================
# 2. DEVICES TABLE
# ======================================

class Device(Base):

    __tablename__ = "devices"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    device_id = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    device_name = Column(
        String(150),
        nullable=False
    )

    connection_type = Column(
        String(50),
        default="BLE"
    )

    bluetooth_address = Column(
        String(100),
        nullable=True
    )

    is_connected = Column(
        Boolean,
        default=False
    )

    status = Column(
        String(50),
        default="Offline"
    )

    registered_at = Column(
        DateTime(timezone=True),
        default=utc_now
    )

    last_connected = Column(
        DateTime(timezone=True),
        nullable=True
    )

    readings = relationship(
        "SensorReading",
        back_populates="device"
    )


# ======================================
# 3. LOCATIONS TABLE
# ======================================

class Location(Base):

    __tablename__ = "locations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    location_name = Column(
        String(200),
        unique=True,
        nullable=False
    )

    latitude = Column(Float, nullable=False)

    longitude = Column(Float, nullable=False)

    aqi = Column(Integer, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now
    )


# ======================================
# 4. USERS TABLE
# ======================================

class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    username = Column(
        String(100),
        unique=True,
        nullable=False
    )

    email = Column(
        String(200),
        unique=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now
    )


# ======================================
# 5. NOTIFICATIONS TABLE
# ======================================

class Notification(Base):

    __tablename__ = "notifications"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    notification_id = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    title = Column(
        String(200),
        nullable=False
    )

    message = Column(
        Text,
        nullable=False
    )

    notification_type = Column(
        String(50),
        default="Information"
    )

    is_read = Column(
        Boolean,
        default=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now
    )
