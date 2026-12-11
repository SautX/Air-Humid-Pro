
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


@dataclass
class ParticulateReading:
    pm1: Optional[float]
    pm25: float
    pm10: float
    timestamp: datetime


class ParticulateSensor:
    """
    Particulate matter sensor abstraction.

    The physical sensor driver must supply actual readings.
    This class validates and normalizes those readings.
    """

    def __init__(self, sensor_name="PM Sensor"):
        self.sensor_name = sensor_name
        self.last_reading = None
        self.is_initialized = False

    def initialize(self):
        """Initialize the sensor abstraction."""
        self.is_initialized = True
        return True

    def process_reading(
        self,
        pm25,
        pm10,
        pm1=None,
        timestamp=None,
    ) -> ParticulateReading:

        if not self.is_initialized:
            raise RuntimeError("Particulate sensor is not initialized.")

        values = {
            "pm25": pm25,
            "pm10": pm10,
        }

        if pm1 is not None:
            values["pm1"] = pm1

        for name, value in values.items():
            if isinstance(value, bool):
                raise ValueError(f"{name} must be numeric.")

            try:
                number = float(value)
            except (TypeError, ValueError):
                raise ValueError(f"{name} must be numeric.")

            if number < 0 or not number < float("inf"):
                raise ValueError(f"{name} cannot be negative or infinite.")

            values[name] = number

        reading = ParticulateReading(
            pm1=values.get("pm1"),
            pm25=values["pm25"],
            pm10=values["pm10"],
            timestamp=timestamp or datetime.now(timezone.utc),
        )

        self.last_reading = reading
        return reading

    def get_last_reading(self):
        return self.last_reading

    def reset(self):
        self.last_reading = None
        self.is_initialized = False
