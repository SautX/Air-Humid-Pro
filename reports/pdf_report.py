
from pathlib import Path
from datetime import datetime

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

from utils.helpers import get_logger


logger = get_logger("AirHumidPro.PDFReport")

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EXPORT_DIR = BASE_DIR / "data" / "exports"


class PDFReportGenerator:
    """Generate PDF sensor and pollution reports."""

    def __init__(self, export_dir=None):
        self.export_dir = Path(export_dir or DEFAULT_EXPORT_DIR)
        self.export_dir.mkdir(parents=True, exist_ok=True)

        self.styles = getSampleStyleSheet()

        self.styles.add(
            ParagraphStyle(
                name="ProjectTitle",
                parent=self.styles["Title"],
                fontSize=22,
                leading=28,
                textColor=colors.HexColor("#17365D"),
                alignment=TA_CENTER,
                spaceAfter=8,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="SectionHeading",
                parent=self.styles["Heading2"],
                textColor=colors.HexColor("#17365D"),
                spaceBefore=10,
                spaceAfter=8,
            )
        )

    @staticmethod
    def _safe_value(value):
        if pd.isna(value):
            return "N/A"

        return str(value)

    @staticmethod
    def _calculate_statistics(dataframe):
        parameters = [
            "temperature",
            "humidity",
            "pm25",
            "pm10",
        ]

        rows = [["Parameter", "Average", "Minimum", "Maximum"]]

        for parameter in parameters:
            if parameter not in dataframe.columns:
                continue

            values = pd.to_numeric(
                dataframe[parameter],
                errors="coerce",
            ).dropna()

            if values.empty:
                continue

            rows.append([
                parameter.upper(),
                round(float(values.mean()), 2),
                round(float(values.min()), 2),
                round(float(values.max()), 2),
            ])

        return rows

    def _create_readings_table(self, dataframe):
        preferred_columns = [
            "timestamp",
            "device_id",
            "temperature",
            "humidity",
            "pm25",
            "pm10",
        ]

        columns = [
            column
            for column in preferred_columns
            if column in dataframe.columns
        ]

        if not columns:
            columns = list(dataframe.columns[:6])

        rows = [
            [column.replace("_", " ").upper() for column in columns]
        ]

        for _, record in dataframe[columns].head(100).iterrows():
            rows.append([
                self._safe_value(record[column])
                for column in columns
            ])

        table = Table(
            rows,
            repeatRows=1,
        )

        table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                    colors.white,
                    colors.HexColor("#EAF0F8"),
                ]),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ])
        )

        return table

    @staticmethod
    def _add_page_number(canvas, document):
        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            15 * mm,
            10 * mm,
            "Air Humid Pro | Sensor Monitoring Report",
        )

        canvas.drawRightString(
            document.pagesize[0] - 15 * mm,
            10 * mm,
            f"Page {document.page}",
        )

        canvas.restoreState()

    def generate_report(
        self,
        readings,
        filename=None,
        report_title="Air Humid Pro Sensor Report",
    ) -> Path:
        """Generate a PDF report from sensor readings."""

        if isinstance(readings, pd.DataFrame):
            dataframe = readings.copy()
        else:
            dataframe = pd.DataFrame(readings)

        if dataframe.empty:
            raise ValueError("No sensor readings provided.")

        filename = filename or (
            f"air_humid_report_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )

        if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
            raise ValueError("Provide a simple filename ending in .pdf.")

        output_path = self.export_dir / filename

        document = SimpleDocTemplate(
            str(output_path),
            pagesize=landscape(A4),
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=18 * mm,
        )

        story = []

        story.append(
            Paragraph(
                report_title,
                self.styles["ProjectTitle"],
            )
        )

        story.append(
            Paragraph(
                "Air Quality and Humidity Monitoring System",
                self.styles["Normal"],
            )
        )

        story.append(Spacer(1, 8 * mm))

        story.append(
            Paragraph(
                "Report Information",
                self.styles["SectionHeading"],
            )
        )

        metadata = [
            ["Project", "Air Humid Pro"],
            ["Generated At", datetime.now().astimezone().isoformat()],
            ["Total Readings", str(len(dataframe))],
            ["Data Source", "Provided sensor dataset"],
        ]

        metadata_table = Table(
            metadata,
            colWidths=[45 * mm, 180 * mm],
        )

        metadata_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF0F8")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7),
            ])
        )

        story.append(metadata_table)
        story.append(Spacer(1, 7 * mm))

        story.append(
            Paragraph(
                "Sensor Statistics",
                self.styles["SectionHeading"],
            )
        )

        statistics = self._calculate_statistics(dataframe)

        statistics_table = Table(
            statistics,
            repeatRows=1,
        )

        statistics_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("PADDING", (0, 0), (-1, -1), 7),
            ])
        )

        story.append(statistics_table)
        story.append(Spacer(1, 7 * mm))

        story.append(
            Paragraph(
                "Sensor Readings",
                self.styles["SectionHeading"],
            )
        )

        story.append(self._create_readings_table(dataframe))

        if len(dataframe) > 100:
            story.append(Spacer(1, 5 * mm))
            story.append(
                Paragraph(
                    "Note: The readings table displays the first 100 records. "
                    "The summary statistics use all supplied records.",
                    self.styles["Italic"],
                )
            )

        document.build(
            story,
            onFirstPage=self._add_page_number,
            onLaterPages=self._add_page_number,
        )

        logger.info("PDF report generated: %s", output_path)

        return output_path
