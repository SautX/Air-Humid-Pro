import asyncio


async def discover_bluetooth_devices(timeout=8):

    try:
        from bleak import BleakScanner
    except ImportError as exc:
        raise RuntimeError(
            "Install bleak: pip install bleak"
        ) from exc

    devices = await BleakScanner.discover(
        timeout=timeout
    )

    return [
        {
            "name": device.name or "Unknown",
            "address": device.address,
            "rssi": getattr(device, "rssi", None)
        }
        for device in devices
    ]


def scan_bluetooth(timeout=8):
    return asyncio.run(
        discover_bluetooth_devices(timeout)
    )