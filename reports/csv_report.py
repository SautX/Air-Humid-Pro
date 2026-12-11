
import csv

from pathlib import Path
from datetime import datetime, timezone
from typing import Optional

from utils.helpers import get_logger


logger = get_logger("AirHumidPro.CSVReport")

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EXPORT_DIR = BASE_DIR / "data" / "exports"


class CSVReportGenerator:
    """Generate CSV reports for Air Humid Pro."""

    def __init__(self, export_dir: Optional[str] = None):
        self.export_dir = Path(export_dir or DEFAULT_EXPORT_DIR)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def generate_report(
        self,
        readings: list[dict],
        filename: Optional[str] = None,
    ) -> Path:
        """Export sensor readings into a CSV file."""

        if not readings:
            raise ValueError("No sensor readings provided.")

        if not all(isinstance(row, dict) for row in readings):
            raise ValueError("Every reading must be a dictionary.")

        filename = filename or (
            f"air_humid_report_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )

        if Path(filename).name != filename or not filename.lower().endswith(".csv"):
            raise ValueError("Provide a simple filename ending in .csv.")

        output_path = self.export_dir / filename

        columns = [
            "device_id",
            "timestamp",
            "temperature",
            "humidity",
            "pm1",
            "pm25",
            "pm10",
            "source",
        ]

        # Include any additional fields present in the readings.
        for row in readings:
            for key in row:
                if key not in columns:
                    columns.append(key)

        with output_path.open(
            "w",
            newline="",
            encoding="utf-8-sig",
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=columns,
                extrasaction="ignore",
            )

            writer.writeheader()
            writer.writerows(readings)

        logger.info("CSV report generated: %s", output_path)

        return output_path

    def generate_summary_report(
        self,
        summary: dict,
        filename: str = "air_humid_summary.csv",
    ) -> Path:
        """Export a dictionary of summary metrics into CSV."""

        if not isinstance(summary, dict) or not summary:
            raise ValueError("Summary must be a non-empty dictionary.")

        if Path(filename).name != filename or not filename.lower().endswith(".csv"):
            raise ValueError("Provide a simple filename ending in .csv.")

        output_path = self.export_dir / filename

        with output_path.open(
            "w",
            newline="",
            encoding="utf-8-sig",
        ) as file:

            writer = csv.writer(file)
            writer.writerow(["Metric", "Value"])

            for key, value in summary.items():
                writer.writerow([key, value])

        logger.info("CSV summary generated: %s", output_path)

        return output_path
