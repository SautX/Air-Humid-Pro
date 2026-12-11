
import math

from datetime import datetime, timezone
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class LocationRecord:
    latitude: float
    longitude: float
    timestamp: str
    device_id: Optional[str] = None
    accuracy_meters: Optional[float] = None


class LocationTracker:
    """Track and manage Air Humid Pro device locations."""

    EARTH_RADIUS_KM = 6371.0

    def __init__(self):
        self.location_history = []

    @staticmethod
    def validate_coordinates(latitude, longitude):
        latitude = float(latitude)
        longitude = float(longitude)

        if not math.isfinite(latitude) or not math.isfinite(longitude):
            raise ValueError("Coordinates must be finite.")

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude.")

        return latitude, longitude

    def add_location(
        self,
        latitude: float,
        longitude: float,
        device_id: Optional[str] = None,
        accuracy_meters: Optional[float] = None,
    ) -> LocationRecord:
        """Store a new location record."""

        latitude, longitude = self.validate_coordinates(
            latitude,
            longitude,
        )

        if accuracy_meters is not None:
            accuracy_meters = float(accuracy_meters)

            if not math.isfinite(accuracy_meters) or accuracy_meters < 0:
                raise ValueError("Invalid location accuracy.")

        record = LocationRecord(
            latitude=latitude,
            longitude=longitude,
            timestamp=datetime.now(timezone.utc).isoformat(),
            device_id=device_id,
            accuracy_meters=accuracy_meters,
        )

        self.location_history.append(record)

        return record

    @classmethod
    def calculate_distance(
        cls,
        latitude1: float,
        longitude1: float,
        latitude2: float,
        longitude2: float,
    ) -> float:
        """Calculate straight-line distance using Haversine formula."""

        latitude1, longitude1 = cls.validate_coordinates(
            latitude1,
            longitude1,
        )

        latitude2, longitude2 = cls.validate_coordinates(
            latitude2,
            longitude2,
        )

        lat1 = math.radians(latitude1)
        lat2 = math.radians(latitude2)

        delta_lat = math.radians(latitude2 - latitude1)
        delta_lon = math.radians(longitude2 - longitude1)

        a = (
            math.sin(delta_lat / 2) ** 2
            + math.cos(lat1)
            * math.cos(lat2)
            * math.sin(delta_lon / 2) ** 2
        )

        c = 2 * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a),
        )

        return round(cls.EARTH_RADIUS_KM * c, 3)

    def get_latest_location(
        self,
        device_id: Optional[str] = None,
    ) -> Optional[dict]:
        """Return the latest location for a device."""

        records = self.location_history

        if device_id:
            records = [
                record
                for record in records
                if record.device_id == device_id
            ]

        if not records:
            return None

        return asdict(records[-1])

    def get_location_history(
        self,
        device_id: Optional[str] = None,
    ) -> list[dict]:
        """Return recorded locations."""

        records = self.location_history

        if device_id:
            records = [
                record
                for record in records
                if record.device_id == device_id
            ]

        return [asdict(record) for record in records]

    def clear_history(self):
        self.location_history.clear()
