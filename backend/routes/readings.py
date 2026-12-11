
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from backend.schemas import AirQualityReading


router = APIRouter(
    prefix="/api/readings",
    tags=["Air Quality Readings"]
)

# Temporary in-memory storage.
# Replace with database CRUD operations later.
readings_data = []


@router.get("/latest")
def get_latest_reading():

    if not readings_data:
        raise HTTPException(
            status_code=404,
            detail="No sensor readings available"
        )

    return readings_data[-1]


@router.get("/all")
def get_all_readings(
    device_id: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=1000)
):

    result = readings_data

    if device_id:
        result = [
            item for item in result
            if item["device_id"] == device_id
        ]

    return {
        "total": len(result),
        "readings": result[-limit:]
    }


@router.post("/submit", status_code=201)
def submit_reading(reading: AirQualityReading):

    data = reading.model_dump(mode="json")

    readings_data.append(data)

    return {
        "success": True,
        "message": "Sensor reading received",
        "data": data
    }


@router.get("/history/{device_id}")
def get_device_history(device_id: str):

    result = [
        item for item in readings_data
        if item["device_id"] == device_id
    ]

    return {
        "device_id": device_id,
        "total": len(result),
        "readings": result
    }


@router.delete("/clear")
def clear_readings():

    readings_data.clear()

    return {
        "success": True,
        "message": "Temporary readings cleared"
    }
