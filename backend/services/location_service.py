
import math


class LocationService:
    """Air Humid Pro geographical location service."""

    def __init__(self):

        self.locations = {}

    @staticmethod
    def validate_coordinates(latitude, longitude):

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude")

        return True

    def add_location(
        self,
        name,
        latitude,
        longitude,
        aqi=None
    ):

        self.validate_coordinates(
            latitude,
            longitude
        )

        location = {

            "location_name": name,

            "latitude": latitude,

            "longitude": longitude,

            "aqi": aqi
        }

        self.locations[name.lower()] = location

        return location

    def get_locations(self):

        return list(self.locations.values())

    def get_location(self, name):

        return self.locations.get(name.lower())

    @staticmethod
    def calculate_distance(
        lat1,
        lon1,
        lat2,
        lon2
    ):

        earth_radius = 6371.0

        lat1 = math.radians(lat1)
        lon1 = math.radians(lon1)

        lat2 = math.radians(lat2)
        lon2 = math.radians(lon2)

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(lat1)
            * math.cos(lat2)
            * math.sin(dlon / 2) ** 2
        )

        c = 2 * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a)
        )

        return round(earth_radius * c, 2)

    def get_nearby_locations(
        self,
        latitude,
        longitude,
        radius_km=10
    ):

        self.validate_coordinates(
            latitude,
            longitude
        )

        nearby = []

        for location in self.locations.values():

            distance = self.calculate_distance(

                latitude,
                longitude,

                location["latitude"],
                location["longitude"]
            )

            if distance <= radius_km:

                item = location.copy()

                item["distance_km"] = distance

                nearby.append(item)

        return sorted(
            nearby,
            key=lambda item: item["distance_km"]
        )


location_service = LocationService()
