
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


@dataclass
class TemperatureReading:
    celsius: float
    fahrenheit: float
    timestamp: datetime


class TemperatureSensor:
    """Temperature sensor abstraction for Air Humid Pro."""

    def __init__(
        self,
        sensor_name="Temperature Sensor",
        minimum=-50.0,
        maximum=100.0,
    ):
        self.sensor_name = sensor_name
        self.minimum = minimum
        self.maximum = maximum
        self.last_reading: Optional[TemperatureReading] = None
        self.is_initialized = False

    def initialize(self):
        self.is_initialized = True
        return True

    @staticmethod
    def celsius_to_fahrenheit(celsius):
        return (celsius * 9 / 5) + 32

    @staticmethod
    def fahrenheit_to_celsius(fahrenheit):
        return (fahrenheit - 32) * 5 / 9

    def process_reading(self, temperature, unit="C"):
        if not self.is_initialized:
            raise RuntimeError("Temperature sensor is not initialized.")

        if isinstance(temperature, bool):
            raise ValueError("Temperature must be numeric.")

        try:
            temperature = float(temperature)
        except (TypeError, ValueError):
            raise ValueError("Temperature must be numeric.")

        if not temperature < float("inf") or not temperature > -float("inf"):
            raise ValueError("Temperature must be finite.")

        unit = unit.upper()

        if unit == "F":
            celsius = self.fahrenheit_to_celsius(temperature)
        elif unit == "C":
            celsius = temperature
        else:
            raise ValueError("Unit must be C or F.")

        if not self.minimum <= celsius <= self.maximum:
            raise ValueError("Temperature is outside the configured range.")

        reading = TemperatureReading(
            celsius=round(celsius, 2),
            fahrenheit=round(self.celsius_to_fahrenheit(celsius), 2),
            timestamp=datetime.now(timezone.utc),
        )

        self.last_reading = reading
        return reading

    def get_last_reading(self):
        return self.last_reading

    def reset(self):
        self.last_reading = None
        self.is_initialized = False
