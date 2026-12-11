
import os
import requests

from typing import Optional
from dotenv import load_dotenv


load_dotenv()


class GoogleMapsService:
    """Google Maps Geocoding API integration."""

    GEOCODING_URL = (
        "https://maps.googleapis.com/maps/api/geocode/json"
    )

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = (
            api_key or os.getenv("GOOGLE_MAPS_API_KEY")
        )

        self.timeout = 15

    def _check_api_key(self):
        if not self.api_key:
            raise ValueError(
                "GOOGLE_MAPS_API_KEY is missing from environment."
            )

    def geocode(self, address: str) -> dict:
        """Convert an address into geographic coordinates."""

        self._check_api_key()

        if not address or not address.strip():
            raise ValueError("Address cannot be empty.")

        response = requests.get(
            self.GEOCODING_URL,
            params={
                "address": address,
                "key": self.api_key,
            },
            timeout=self.timeout,
        )

        response.raise_for_status()

        data = response.json()

        if data.get("status") != "OK":
            raise RuntimeError(
                f"Google Geocoding error: {data.get('status')}"
            )

        result = data["results"][0]

        coordinates = result["geometry"]["location"]

        return {
            "address": result["formatted_address"],
            "latitude": coordinates["lat"],
            "longitude": coordinates["lng"],
            "place_id": result.get("place_id"),
            "source": "Google Maps Geocoding API",
        }

    def reverse_geocode(
        self,
        latitude: float,
        longitude: float,
    ) -> dict:
        """Convert geographic coordinates into an address."""

        self._check_api_key()

        self._validate_coordinates(latitude, longitude)

        response = requests.get(
            self.GEOCODING_URL,
            params={
                "latlng": f"{latitude},{longitude}",
                "key": self.api_key,
            },
            timeout=self.timeout,
        )

        response.raise_for_status()

        data = response.json()

        if data.get("status") != "OK":
            raise RuntimeError(
                f"Google Reverse Geocoding error: {data.get('status')}"
            )

        result = data["results"][0]

        return {
            "address": result["formatted_address"],
            "latitude": latitude,
            "longitude": longitude,
            "place_id": result.get("place_id"),
            "source": "Google Maps Geocoding API",
        }

    @staticmethod
    def _validate_coordinates(latitude, longitude):
        if not -90 <= float(latitude) <= 90:
            raise ValueError("Latitude must be between -90 and 90.")

        if not -180 <= float(longitude) <= 180:
            raise ValueError("Longitude must be between -180 and 180.")


def get_google_maps_directions_url(
    origin: str,
    destination: str,
    travel_mode: str = "driving",
) -> str:
    """Generate a Google Maps directions URL."""

    from urllib.parse import urlencode

    if travel_mode not in {
        "driving",
        "walking",
        "bicycling",
        "transit",
    }:
        raise ValueError("Unsupported travel mode.")

    params = {
        "api": "1",
        "origin": origin,
        "destination": destination,
        "travelmode": travel_mode,
    }

    return (
        "https://www.google.com/maps/dir/?"
        + urlencode(params)
    )
