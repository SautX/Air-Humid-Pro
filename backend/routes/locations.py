
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional


router = APIRouter(
    prefix="/api/locations",
    tags=["Location Monitoring"]
)


class LocationRequest(BaseModel):

    location_name: str

    latitude: float = Field(ge=-90, le=90)

    longitude: float = Field(ge=-180, le=180)

    aqi: Optional[int] = Field(
        default=None,
        ge=0,
        le=500
    )


locations = {}


@router.post("/add")
def add_location(location: LocationRequest):

    key = location.location_name.strip().lower()

    if not key:
        raise HTTPException(
            status_code=400,
            detail="Location name cannot be empty"
        )

    if key in locations:
        raise HTTPException(
            status_code=409,
            detail="Location already exists"
        )

    locations[key] = location.model_dump()

    return {
        "success": True,
        "message": "Location added successfully",
        "location": locations[key]
    }


@router.get("/all")
def get_locations():

    return {
        "total": len(locations),
        "locations": list(locations.values())
    }


@router.get("/search/{location_name}")
def search_location(location_name: str):

    result = locations.get(location_name.strip().lower())

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Location not found"
        )

    return result


@router.put("/update/{location_name}")
def update_location(
    location_name: str,
    location: LocationRequest
):

    key = location_name.strip().lower()

    if key not in locations:
        raise HTTPException(
            status_code=404,
            detail="Location not found"
        )

    locations[key] = location.model_dump()

    return {
        "success": True,
        "message": "Location updated",
        "location": locations[key]
    }


@router.delete("/delete/{location_name}")
def delete_location(location_name: str):

    key = location_name.strip().lower()

    if key not in locations:
        raise HTTPException(
            status_code=404,
            detail="Location not found"
        )

    del locations[key]

    return {
        "success": True,
        "message": "Location deleted successfully"
    }
