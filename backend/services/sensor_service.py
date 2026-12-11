
from datetime import datetime, timezone
from typing import Optional
import random


class SensorService:
    """Air Humid Pro sensor data management."""

    def __init__(self):

        self.device_id = "AIR-HUMID-001"

        self.location = "Hooghly, West Bengal"

    def generate_simulated_reading(self):

        return {

            "device_id": self.device_id,

            "location": self.location,

            "pm1": round(random.uniform(5, 30), 2),

            "pm25": round(random.uniform(10, 100), 2),

            "pm10": round(random.uniform(20, 150), 2),

            "temperature": round(
                random.uniform(20, 35), 2
            ),

            "humidity": round(
                random.uniform(35, 85), 2
            ),

            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "source": "simulation"
        }

    def validate_reading(self, reading: dict):

        required_fields = [
            "device_id",
            "pm25",
            "pm10",
            "temperature",
            "humidity"
        ]

        for field in required_fields:

            if field not in reading:
                raise ValueError(
                    f"Missing sensor field: {field}"
                )

        for field in ["pm1", "pm25", "pm10"]:

            value = reading.get(field)

            if value is not None and value < 0:
                raise ValueError(
                    f"Invalid particulate measurement: {field}"
                )

        humidity = reading["humidity"]

        if not 0 <= humidity <= 100:

            raise ValueError(
                "Humidity must be between 0 and 100"
            )

        return True

    def process_reading(self, reading: dict):

        self.validate_reading(reading)

        processed = reading.copy()

        processed["processed_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        processed["device_status"] = "Active"

        return processed

    def get_sensor_status(self):

        return {

            "device_id": self.device_id,

            "status": "Simulation Mode",

            "message": "Sensor service initialized"
        }


sensor_service = SensorService()
