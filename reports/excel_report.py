
from pathlib import Path
from datetime import datetime

import pandas as pd

from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment,
    Border,
    Side,
)

from openpyxl.utils import get_column_letter

from utils.helpers import get_logger


logger = get_logger("AirHumidPro.ExcelReport")

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EXPORT_DIR = BASE_DIR / "data" / "exports"


class ExcelReportGenerator:
    """Generate formatted Excel reports."""

    def __init__(self, export_dir=None):
        self.export_dir = Path(export_dir or DEFAULT_EXPORT_DIR)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def calculate_summary(dataframe: pd.DataFrame) -> pd.DataFrame:
        """Calculate summary statistics for available measurements."""

        parameters = [
            "temperature",
            "humidity",
            "pm1",
            "pm25",
            "pm10",
        ]

        rows = []

        for parameter in parameters:
            if parameter not in dataframe.columns:
                continue

            values = pd.to_numeric(
                dataframe[parameter],
                errors="coerce",
            ).dropna()

            if values.empty:
                continue

            rows.append({
                "Parameter": parameter,
                "Average": round(float(values.mean()), 2),
                "Minimum": round(float(values.min()), 2),
                "Maximum": round(float(values.max()), 2),
                "Median": round(float(values.median()), 2),
            })

        return pd.DataFrame(rows)

    @staticmethod
    def format_worksheet(worksheet):
        """Apply professional formatting to an Excel worksheet."""

        header_fill = PatternFill(
            fill_type="solid",
            fgColor="17365D",
        )

        header_font = Font(
            bold=True,
            color="FFFFFF",
            size=11,
        )

        thin_border = Border(
            bottom=Side(
                style="thin",
                color="D9E2F3",
            )
        )

        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
            )
            cell.border = thin_border

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for column_cells in worksheet.columns:
            column_letter = get_column_letter(
                column_cells[0].column
            )

            max_length = max(
                len(str(cell.value or ""))
                for cell in column_cells
            )

            worksheet.column_dimensions[column_letter].width = min(
                max(max_length + 3, 12),
                35,
            )

    def generate_report(
        self,
        readings: list[dict] | pd.DataFrame,
        filename=None,
    ) -> Path:
        """Generate an Excel workbook with readings and summary."""

        if isinstance(readings, pd.DataFrame):
            dataframe = readings.copy()
        else:
            dataframe = pd.DataFrame(readings)

        if dataframe.empty:
            raise ValueError("No sensor readings provided.")

        filename = filename or (
            f"air_humid_report_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )

        if Path(filename).name != filename or not filename.lower().endswith(".xlsx"):
            raise ValueError("Provide a simple filename ending in .xlsx.")

        output_path = self.export_dir / filename

        summary = self.calculate_summary(dataframe)

        with pd.ExcelWriter(
            output_path,
            engine="openpyxl",
        ) as writer:

            dataframe.to_excel(
                writer,
                sheet_name="Sensor Readings",
                index=False,
            )

            summary.to_excel(
                writer,
                sheet_name="Summary",
                index=False,
            )

            metadata = pd.DataFrame([
                {
                    "Property": "Project",
                    "Value": "Air Humid Pro",
                },
                {
                    "Property": "Generated At",
                    "Value": datetime.now().isoformat(),
                },
                {
                    "Property": "Total Readings",
                    "Value": len(dataframe),
                },
            ])

            metadata.to_excel(
                writer,
                sheet_name="Report Information",
                index=False,
            )

            for worksheet in writer.book.worksheets:
                self.format_worksheet(worksheet)

        logger.info("Excel report generated: %s", output_path)

        return output_path
