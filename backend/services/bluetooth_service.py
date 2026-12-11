
import asyncio
from bleak import BleakScanner, BleakClient


class BluetoothService:
    """Air Humid Pro BLE communication service."""

    def __init__(self):

        self.client = None
        self.device_address = None

    async def scan_devices(self, timeout=5.0):

        discovered = await BleakScanner.discover(
            timeout=timeout
        )

        devices = []

        for device in discovered:

            devices.append({

                "name": device.name or "Unknown Device",

                "address": device.address,

                "rssi": getattr(device, "rssi", None)

            })

        return devices

    async def connect_device(self, address):

        if self.client and self.client.is_connected:

            await self.client.disconnect()

        self.client = BleakClient(address)

        connected = await self.client.connect()

        if connected:

            self.device_address = address

        else:

            self.client = None
            self.device_address = None

        return {
            "success": bool(connected),
            "address": address,
            "message": (
                "Bluetooth connected"
                if connected
                else "Bluetooth connection failed"
            )
        }

    async def disconnect_device(self):

        if self.client and self.client.is_connected:

            await self.client.disconnect()

        self.client = None
        self.device_address = None

        return {
            "success": True,
            "message": "Bluetooth disconnected"
        }

    async def read_sensor_data(self, characteristic_uuid):

        if not self.client or not self.client.is_connected:

            raise ConnectionError(
                "Bluetooth device is not connected"
            )

        raw_data = await self.client.read_gatt_char(
            characteristic_uuid
        )

        return raw_data

    def get_connection_status(self):

        connected = (
            self.client is not None
            and self.client.is_connected
        )

        return {

            "connected": connected,

            "device_address": self.device_address,

            "status": (
                "Connected" if connected else "Disconnected"
            )
        }


bluetooth_service = BluetoothService()
