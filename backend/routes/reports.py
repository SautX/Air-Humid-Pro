
from io import BytesIO
from pathlib import Path
from datetime import datetime

import pandas as pd

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from backend.routes.readings import readings_data


router = APIRouter(
    prefix="/api/reports",
    tags=["Reports and Downloads"]
)


EXPORT_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "exports"
)

EXPORT_DIR.mkdir(parents=True, exist_ok=True)


def prepare_report():

    if not readings_data:
        raise HTTPException(
            status_code=404,
            detail="No sensor readings available for export"
        )

    return pd.DataFrame(readings_data)


@router.get("/preview")
def preview_report():

    df = prepare_report()

    return {
        "total_records": len(df),
        "columns": list(df.columns),
        "records": df.to_dict(orient="records")
    }


@router.get("/excel")
def download_excel():

    df = prepare_report()

    buffer = BytesIO()

    with pd.ExcelWriter(
        buffer,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name="Air Quality Data"
        )

    buffer.seek(0)

    filename = "air_humid_pro_report.xlsx"

    return StreamingResponse(
        buffer,
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        headers={
            "Content-Disposition":
                f'attachment; filename="{filename}"'
        }
    )


@router.get("/csv")
def download_csv():

    df = prepare_report()

    buffer = BytesIO(
        df.to_csv(index=False).encode("utf-8")
    )

    filename = "air_humid_pro_report.csv"

    return StreamingResponse(
        buffer,
        media_type="text/csv",
        headers={
            "Content-Disposition":
                f'attachment; filename="{filename}"'
        }
    )


@router.post("/save")
def save_excel_report():

    df = prepare_report()

    filename = (
        "air_humid_pro_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".xlsx"
    )

    file_path = EXPORT_DIR / filename

    df.to_excel(
        file_path,
        index=False,
        engine="openpyxl"
    )

    return {
        "success": True,
        "message": "Excel report saved successfully",
        "filename": filename,
        "records": len(df)
    }
