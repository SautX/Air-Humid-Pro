async def scan_ble(timeout=8.0):

    try:
        from bleak import BleakScanner

    except ImportError:
        raise RuntimeError(
            "Install bleak: pip install bleak"
        )

    devices = await BleakScanner.discover(
        timeout=timeout
    )

    return [
        {
            "name": device.name or "Unknown BLE device",
            "address": device.address,
            "rssi": getattr(device, "rssi", None)
        }
        for device in devices
    ]