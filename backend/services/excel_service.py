
from pathlib import Path
from datetime import datetime

import pandas as pd


class ExcelService:
    """Air Humid Pro reporting service."""

    def __init__(self):

        self.base_dir = (
            Path(__file__).resolve().parents[2]
        )

        self.export_dir = (
            self.base_dir / "data" / "exports"
        )

        self.export_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def prepare_dataframe(self, readings):

        if not readings:
            raise ValueError(
                "No sensor data available for export"
            )

        return pd.DataFrame(readings)

    def generate_excel(self, readings):

        df = self.prepare_dataframe(readings)

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = (
            f"air_humid_pro_{timestamp}.xlsx"
        )

        file_path = self.export_dir / filename

        with pd.ExcelWriter(
            file_path,
            engine="openpyxl"
        ) as writer:

            df.to_excel(
                writer,
                sheet_name="Air Quality",
                index=False
            )

            if "location" in df.columns:

                location_summary = (
                    df.groupby("location")
                    .size()
                    .reset_index(name="Reading Count")
                )

                location_summary.to_excel(
                    writer,
                    sheet_name="Location Summary",
                    index=False
                )

        return {
            "success": True,
            "filename": filename,
            "file_path": str(file_path),
            "total_records": len(df)
        }

    def generate_csv(self, readings):

        df = self.prepare_dataframe(readings)

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = (
            f"air_humid_pro_{timestamp}.csv"
        )

        file_path = self.export_dir / filename

        df.to_csv(
            file_path,
            index=False
        )

        return {
            "success": True,
            "filename": filename,
            "file_path": str(file_path),
            "total_records": len(df)
        }

    def get_export_files(self):

        files = []

        for file_path in self.export_dir.iterdir():

            if file_path.is_file():

                files.append({

                    "filename": file_path.name,

                    "size_bytes": file_path.stat().st_size,

                    "extension": file_path.suffix
                })

        return files


excel_service = ExcelService()
