
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field


router = APIRouter(
    prefix="/api/devices",
    tags=["IoT Device Management"]
)


class DeviceRegistration(BaseModel):
    device_id: str
    device_name: str
    connection_type: str = "BLE"


devices = {}


@router.post("/register")
def register_device(device: DeviceRegistration):

    if device.device_id in devices:
        raise HTTPException(
            status_code=409,
            detail="Device already registered"
        )

    data = {
        **device.model_dump(),
        "is_connected": False,
        "status": "Offline",
        "registered_at": datetime.now(timezone.utc).isoformat(),
        "last_connected": None
    }

    devices[device.device_id] = data

    return {
        "success": True,
        "message": "Device registered successfully",
        "device": data
    }


@router.get("/all")
def get_devices():

    return {
        "total": len(devices),
        "devices": list(devices.values())
    }


@router.get("/{device_id}")
def get_device(device_id: str):

    device = devices.get(device_id)

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    return device


@router.post("/{device_id}/connect")
def connect_device(device_id: str):

    device = devices.get(device_id)

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    # This updates application status only.
    # Actual Bluetooth pairing is not performed here.
    device["is_connected"] = True
    device["status"] = "Connected"
    device["last_connected"] = datetime.now(
        timezone.utc
    ).isoformat()

    return {
        "success": True,
        "message": "Demo device status updated",
        "device": device
    }


@router.post("/{device_id}/disconnect")
def disconnect_device(device_id: str):

    device = devices.get(device_id)

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    device["is_connected"] = False
    device["status"] = "Offline"

    return {
        "success": True,
        "message": "Device disconnected",
        "device": device
    }


@router.delete("/{device_id}")
def delete_device(device_id: str):

    if device_id not in devices:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    del devices[device_id]

    return {
        "success": True,
        "message": "Device removed successfully"
    }
