
from fastapi import APIRouter, HTTPException
from statistics import mean

from backend.routes.readings import readings_data


router = APIRouter(
    prefix="/api/analytics",
    tags=["Air Quality Analytics"]
)


@router.get("/summary")
def analytics_summary():

    if not readings_data:
        raise HTTPException(
            status_code=404,
            detail="No readings available for analysis"
        )

    numeric_fields = [
        "pm1",
        "pm25",
        "pm10",
        "temperature",
        "humidity",
        "aqi"
    ]

    summary = {}

    for field in numeric_fields:

        values = [
            item[field]
            for item in readings_data
            if item.get(field) is not None
        ]

        if values:

            summary[field] = {
                "average": round(mean(values), 2),
                "minimum": min(values),
                "maximum": max(values)
            }

    return {
        "success": True,
        "total_readings": len(readings_data),
        "summary": summary
    }


@router.get("/pollution")
def pollution_analysis():

    if not readings_data:
        raise HTTPException(
            status_code=404,
            detail="No pollution data available"
        )

    result = []

    for item in readings_data:

        result.append({
            "timestamp": item["timestamp"],
            "device_id": item["device_id"],
            "pm25": item.get("pm25"),
            "pm10": item.get("pm10"),
            "aqi": item.get("aqi")
        })

    return {
        "total": len(result),
        "pollution_data": result
    }


@router.get("/environment")
def environmental_analysis():

    if not readings_data:
        raise HTTPException(
            status_code=404,
            detail="No environmental data available"
        )

    result = []

    for item in readings_data:

        result.append({
            "timestamp": item["timestamp"],
            "temperature": item.get("temperature"),
            "humidity": item.get("humidity")
        })

    return {
        "total": len(result),
        "environmental_data": result
    }


@router.get("/device/{device_id}")
def device_analytics(device_id: str):

    result = [
        item for item in readings_data
        if item["device_id"] == device_id
    ]

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No readings found for this device"
        )

    return {
        "device_id": device_id,
        "total_readings": len(result),
        "readings": result
    }
