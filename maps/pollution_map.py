
import folium

from pathlib import Path
from typing import Optional


class PollutionMap:
    """Interactive pollution mapping for Air Humid Pro."""

    CATEGORY_COLORS = {
        "Good": "green",
        "Satisfactory": "lightgreen",
        "Moderate": "orange",
        "Poor": "red",
        "Very Poor": "darkred",
        "Severe": "purple",
        "Unavailable": "gray",
        "Out of range": "black",
    }

    def __init__(
        self,
        center_latitude: float = 22.5726,
        center_longitude: float = 88.3639,
        zoom_start: int = 10,
    ):
        self._validate_coordinates(
            center_latitude,
            center_longitude,
        )

        self.map = folium.Map(
            location=[
                center_latitude,
                center_longitude,
            ],
            zoom_start=zoom_start,
            control_scale=True,
        )

        self.marker_count = 0

    @staticmethod
    def _validate_coordinates(latitude, longitude):
        if not -90 <= float(latitude) <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= float(longitude) <= 180:
            raise ValueError("Invalid longitude.")

    def add_pollution_marker(
        self,
        latitude: float,
        longitude: float,
        pm25: Optional[float] = None,
        pm10: Optional[float] = None,
        particulate_index: Optional[float] = None,
        category: str = "Unavailable",
        location_name: str = "Monitoring Location",
        device_id: Optional[str] = None,
    ):
        """Add one pollution monitoring location to the map."""

        self._validate_coordinates(latitude, longitude)

        color = self.CATEGORY_COLORS.get(category, "gray")

        popup_html = f"""
        <div style="width:240px">
            <h4>{location_name}</h4>
            <b>Device:</b> {device_id or "Unknown"}<br>
            <b>PM2.5:</b> {pm25 if pm25 is not None else "N/A"} µg/m³<br>
            <b>PM10:</b> {pm10 if pm10 is not None else "N/A"} µg/m³<br>
            <b>Particulate index:</b>
                {particulate_index if particulate_index is not None else "N/A"}<br>
            <b>Category:</b> {category}
        </div>
        """

        folium.CircleMarker(
            location=[latitude, longitude],
            radius=9,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.75,
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=location_name,
        ).add_to(self.map)

        self.marker_count += 1

    def add_device_marker(
        self,
        latitude: float,
        longitude: float,
        device_name: str,
    ):
        """Add a separate marker for an IoT device."""

        self._validate_coordinates(latitude, longitude)

        folium.Marker(
            location=[latitude, longitude],
            tooltip=device_name,
            popup=f"IoT Device: {device_name}",
            icon=folium.Icon(
                color="blue",
                icon="microchip",
                prefix="fa",
            ),
        ).add_to(self.map)

    def add_legend(self):
        """Add pollution category legend."""

        legend_html = """
        <div style="
            position: fixed;
            bottom: 30px;
            left: 30px;
            z-index: 9999;
            background: white;
            padding: 12px;
            border: 1px solid #777;
            border-radius: 6px;
            font-size: 12px;
        ">
            <b>Particulate Index Categories</b><br>
            <span style="color:green">●</span> Good<br>
            <span style="color:lightgreen">●</span> Satisfactory<br>
            <span style="color:orange">●</span> Moderate<br>
            <span style="color:red">●</span> Poor<br>
            <span style="color:darkred">●</span> Very Poor<br>
            <span style="color:purple">●</span> Severe<br>
        </div>
        """

        self.map.get_root().html.add_child(
            folium.Element(legend_html)
        )

    def save(self, filepath: str | Path) -> Path:
        """Save the interactive map as an HTML file."""

        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        self.map.save(str(path))

        return path

    def get_map(self):
        """Return the Folium map object for Streamlit rendering."""

        return self.map


def create_pollution_map(
    locations: list[dict],
    center=(22.5726, 88.3639),
):
    """Create a map from a list of location dictionaries."""

    pollution_map = PollutionMap(
        center_latitude=center[0],
        center_longitude=center[1],
    )

    for location in locations:
        pollution_map.add_pollution_marker(
            latitude=location["latitude"],
            longitude=location["longitude"],
            pm25=location.get("pm25"),
            pm10=location.get("pm10"),
            particulate_index=location.get("particulate_index"),
            category=location.get("category", "Unavailable"),
            location_name=location.get(
                "location_name",
                "Monitoring Location",
            ),
            device_id=location.get("device_id"),
        )

    pollution_map.add_legend()

    return pollution_map.get_map()
