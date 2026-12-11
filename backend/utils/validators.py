
from typing import Any


def is_numeric(value: Any) -> bool:
    """Check whether a value can be converted to a finite number."""
    try:
        number = float(value)
        return number == number and abs(number) != float("inf")
    except (TypeError, ValueError, OverflowError):
        return False


def validate_temperature(value: Any) -> bool:
    return is_numeric(value) and -50 <= float(value) <= 100


def validate_humidity(value: Any) -> bool:
    return is_numeric(value) and 0 <= float(value) <= 100


def validate_pm25(value: Any) -> bool:
    return is_numeric(value) and float(value) >= 0


def validate_pm10(value: Any) -> bool:
    return is_numeric(value) and float(value) >= 0


def validate_sensor_reading(data: dict) -> tuple[bool, list[str]]:
    """Validate a complete air-quality sensor reading."""

    if not isinstance(data, dict):
        return False, ["Sensor data must be a dictionary."]

    validators = {
        "temperature": validate_temperature,
        "humidity": validate_humidity,
        "pm25": validate_pm25,
        "pm10": validate_pm10,
    }

    errors = []

    for field, validator in validators.items():
        if field not in data:
            errors.append(f"Missing field: {field}")
        elif not validator(data[field]):
            errors.append(f"Invalid value for {field}: {data[field]}")

    return len(errors) == 0, errors


def validate_device_id(device_id: str) -> bool:
    return (
        isinstance(device_id, str)
        and 1 <= len(device_id.strip()) <= 100
    )


def validate_mac_address(address: str) -> bool:
    """Validate a Bluetooth MAC address."""
    import re

    if not isinstance(address, str):
        return False

    pattern = r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$"
    return re.fullmatch(pattern, address.strip()) is not None
