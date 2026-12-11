
import json
import logging
import math
import re

from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def get_logger(name: str) -> logging.Logger:
    """Create a reusable application logger."""

    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(logging.INFO)

        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
            )
        )

        logger.addHandler(handler)

    return logger


def current_timestamp() -> datetime:
    return datetime.now(timezone.utc)


def timestamp_string() -> str:
    return current_timestamp().isoformat()


def safe_float(value: Any, default=None):
    try:
        result = float(value)

        if not math.isfinite(result):
            return default

        return result

    except (TypeError, ValueError, OverflowError):
        return default


def clean_device_name(name: str) -> str:
    if not isinstance(name, str):
        return "Unknown Device"

    cleaned = re.sub(r"[^a-zA-Z0-9 _-]", "", name)
    return cleaned.strip() or "Unknown Device"


def ensure_directory(path: str | Path) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def save_json(data: dict, filepath: str | Path) -> Path:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, default=str)

    return path


def load_json(filepath: str | Path, default=None):
    path = Path(filepath)

    if not path.exists():
        return default

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def round_sensor_value(value, decimals=2):
    number = safe_float(value)

    if number is None:
        return None

    return round(number, decimals)


def format_sensor_reading(data: dict) -> dict:
    """Normalize the supported sensor fields."""
    fields = ("temperature", "humidity", "pm25", "pm10")

    return {
        field: round_sensor_value(data.get(field))
        for field in fields
    }
