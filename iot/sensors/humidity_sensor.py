
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


@dataclass
class HumidityReading:
    relative_humidity: float
    unit: str
    timestamp: datetime


class HumiditySensor:
    """Humidity sensor abstraction for Air Humid Pro."""

    def __init__(
        self,
        sensor_name="Humidity Sensor",
        minimum=0.0,
        maximum=100.0,
    ):
        self.sensor_name = sensor_name
        self.minimum = minimum
        self.maximum = maximum
        self.last_reading: Optional[HumidityReading] = None
        self.is_initialized = False

    def initialize(self):
        self.is_initialized = True
        return True

    def process_reading(self, humidity):
        if not self.is_initialized:
            raise RuntimeError("Humidity sensor is not initialized.")

        if isinstance(humidity, bool):
            raise ValueError("Humidity must be numeric.")

        try:
            humidity = float(humidity)
        except (TypeError, ValueError):
            raise ValueError("Humidity must be numeric.")

        if not 0 <= humidity <= 100:
            raise ValueError("Humidity must be between 0 and 100.")

        reading = HumidityReading(
            relative_humidity=round(humidity, 2),
            unit="%",
            timestamp=datetime.now(timezone.utc),
        )

        self.last_reading = reading
        return reading

    def get_last_reading(self):
        return self.last_reading

    def reset(self):
        self.last_reading = None
        self.is_initialized = False
