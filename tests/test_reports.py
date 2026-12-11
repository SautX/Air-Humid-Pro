
import pandas as pd
import pytest

from reports.csv_report import CSVReportGenerator
from reports.excel_report import ExcelReportGenerator
from reports.pdf_report import PDFReportGenerator


@pytest.fixture
def sample_readings():
    return [
        {
            "device_id": "AIR-HUMID-001",
            "timestamp": "2026-12-11T10:00:00Z",
            "temperature": 28.5,
            "humidity": 65.0,
            "pm1": 10.0,
            "pm25": 32.0,
            "pm10": 70.0,
            "source": "SIMULATED",
        },
        {
            "device_id": "AIR-HUMID-001",
            "timestamp": "2026-12-11T11:00:00Z",
            "temperature": 29.0,
            "humidity": 63.0,
            "pm1": 12.0,
            "pm25": 35.0,
            "pm10": 75.0,
            "source": "SIMULATED",
        },
    ]


def test_csv_report_generation(tmp_path, sample_readings):
    generator = CSVReportGenerator(
        export_dir=tmp_path
    )

    output = generator.generate_report(
        sample_readings,
        filename="test_report.csv",
    )

    assert output.exists()
    assert output.suffix == ".csv"

    dataframe = pd.read_csv(output)

    assert len(dataframe) == 2
    assert "pm25" in dataframe.columns


def test_csv_empty_data_rejected(tmp_path):
    generator = CSVReportGenerator(
        export_dir=tmp_path
    )

    with pytest.raises(ValueError):
        generator.generate_report([])


def test_excel_report_generation(tmp_path, sample_readings):
    generator = ExcelReportGenerator(
        export_dir=tmp_path
    )

    output = generator.generate_report(
        sample_readings,
        filename="test_report.xlsx",
    )

    assert output.exists()
    assert output.stat().st_size > 0

    workbook = pd.ExcelFile(output)

    assert "Sensor Readings" in workbook.sheet_names
    assert "Summary" in workbook.sheet_names
    assert "Report Information" in workbook.sheet_names


def test_excel_summary(sample_readings):
    generator = ExcelReportGenerator()

    dataframe = pd.DataFrame(sample_readings)

    summary = generator.calculate_summary(dataframe)

    assert not summary.empty
    assert "Parameter" in summary.columns
    assert "Average" in summary.columns


def test_pdf_report_generation(tmp_path, sample_readings):
    generator = PDFReportGenerator(
        export_dir=tmp_path
    )

    output = generator.generate_report(
        sample_readings,
        filename="test_report.pdf",
    )

    assert output.exists()
    assert output.stat().st_size > 0

    with output.open("rb") as file:
        assert file.read(5) == b"%PDF-"


def test_pdf_empty_data_rejected(tmp_path):
    generator = PDFReportGenerator(
        export_dir=tmp_path
    )

    with pytest.raises(ValueError):
        generator.generate_report([])


def test_invalid_report_filename(tmp_path, sample_readings):
    generator = CSVReportGenerator(
        export_dir=tmp_path
    )

    with pytest.raises(ValueError):
        generator.generate_report(
            sample_readings,
            filename="../outside.csv",
        )
