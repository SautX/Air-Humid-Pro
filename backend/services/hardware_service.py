
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from backend.database import crud


ALLOWED_FIELDS = {
    "pm1",
    "pm25",
    "pm10",
    "temperature",
    "humidity",
    "aqi",
}


def validate_hardware_reading(data: dict) -> dict:
    """Validate real sensor measurements without requiring every field."""

    if not isinstance(data, dict):
        raise ValueError("Reading must be a dictionary.")

    device_id = str(data.get("device_id", "")).strip()

    if not device_id:
        raise ValueError("device_id is required.")

    values = {}

    for field in ALLOWED_FIELDS:
        value = data.get(field)

        if value is None:
            continue

        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field} must be numeric.")

        if field in {"pm1", "pm25", "pm10"} and value < 0:
            raise ValueError(f"{field} cannot be negative.")

        if field == "humidity" and not 0 <= value <= 100:
            raise ValueError("Humidity must be between 0 and 100.")

        if field == "temperature" and not -80 <= value <= 100:
            raise ValueError("Temperature is outside the accepted range.")

        if field == "aqi":
            if not value.is_integer() or value < 0:
                raise ValueError("AQI must be a non-negative integer.")
            value = int(value)

        values[field] = value

    if not values:
        raise ValueError("At least one valid sensor measurement is required.")

    source = data.get("source", "hardware")

    if source != "hardware":
        raise ValueError("Only real hardware readings are accepted.")

    timestamp = data.get("timestamp")

    if timestamp:
        try:
            timestamp = datetime.fromisoformat(
                str(timestamp).replace("Z", "+00:00")
            )
        except ValueError:
            raise ValueError("Invalid timestamp format.")
    else:
        timestamp = datetime.now(timezone.utc)

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    return {
        "device_id": device_id,
        "device_type": str(data.get("device_type", "Unknown")),
        "device_name": str(
            data.get("device_name", device_id)
        ),
        "connection_type": str(
            data.get("connection_type", "USB_SERIAL")
        ),
        "bluetooth_address": data.get("bluetooth_address"),
        "location": data.get("location"),
        "latitude": data.get("latitude"),
        "longitude": data.get("longitude"),
        "timestamp": timestamp,
        "source": "hardware",
        "values": values,
    }


def process_hardware_reading(
    db: Session,
    data: dict
) -> dict:
    """Register the device and persist its actual sensor reading."""

    reading = validate_hardware_reading(data)

    device_data = {
        "device_id": reading["device_id"],
        "device_name": reading["device_name"],
        "connection_type": reading["connection_type"],
        "bluetooth_address": reading["bluetooth_address"],
        "is_connected": True,
        "status": "Connected",
    }

    try:
        # Register device first because SensorReading.device_id
        # references devices.device_id.
        crud.register_device(db, device_data)

        crud.update_device_status(
            db,
            reading["device_id"],
            True
        )

        reading_data = {
            "device_id": reading["device_id"],
            "location": reading["location"],
            "latitude": reading["latitude"],
            "longitude": reading["longitude"],
            "timestamp": reading["timestamp"],
            "source": "hardware",
            **reading["values"],
        }

        saved_reading = crud.create_sensor_reading(
            db,
            reading_data
        )

        return {
            "accepted": True,
            "persisted": True,
            "message": "Hardware reading saved successfully.",
            "device_id": reading["device_id"],
            "reading_id": saved_reading.id,
            "timestamp": saved_reading.timestamp.isoformat(),
        }

    except Exception:
        db.rollback()
        raise
