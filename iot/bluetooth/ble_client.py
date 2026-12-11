
import asyncio
import json

from dataclasses import dataclass
from typing import Optional, Callable, Any

from bleak import BleakClient, BleakScanner

from iot.bluetooth.bluetooth_config import BLUETOOTH_CONFIG
from utils.validators import validate_sensor_reading
from utils.helpers import (
    get_logger,
    safe_float,
    timestamp_string,
)


logger = get_logger("AirHumidPro.Bluetooth")


@dataclass
class BluetoothDevice:
    name: str
    address: str
    rssi: Optional[int] = None


class BLEClient:
    """Bluetooth Low Energy client for Air Humid Pro."""

    def __init__(self):
        self.client: Optional[BleakClient] = None
        self.device_address: Optional[str] = None
        self.connected = False

    async def scan_devices(
        self,
        timeout: Optional[float] = None,
    ) -> list[BluetoothDevice]:
        """Scan for nearby Bluetooth Low Energy devices."""

        scan_time = timeout or BLUETOOTH_CONFIG.SCAN_TIMEOUT

        logger.info("Starting BLE scan...")

        discovered = await BleakScanner.discover(
            timeout=scan_time,
            return_adv=True,
        )

        devices = []

        for address, result in discovered.items():
            device, advertisement = result

            name = (
                device.name
                or advertisement.local_name
                or "Unknown Device"
            )

            rssi = getattr(advertisement, "rssi", None)

            devices.append(
                BluetoothDevice(
                    name=name,
                    address=address,
                    rssi=rssi,
                )
            )

        logger.info("Found %d BLE devices.", len(devices))

        return devices

    async def find_device(
        self,
        device_name: Optional[str] = None,
        address: Optional[str] = None,
        timeout: Optional[float] = None,
    ) -> Optional[BluetoothDevice]:
        """Find a device by its advertised name or Bluetooth address."""

        target_name = (
            device_name or BLUETOOTH_CONFIG.DEVICE_NAME
        ).casefold()

        target_address = (
            address or BLUETOOTH_CONFIG.DEVICE_ADDRESS
        ).casefold()

        devices = await self.scan_devices(timeout)

        for device in devices:
            if target_address and device.address.casefold() == target_address:
                return device

            if target_name and target_name in device.name.casefold():
                return device

        return None

    async def connect(
        self,
        address: Optional[str] = None,
    ) -> bool:
        """Connect to a BLE device."""

        target = (
            address or BLUETOOTH_CONFIG.DEVICE_ADDRESS
        )

        if not target:
            device = await self.find_device()

            if device is None:
                logger.warning("Air Humid Pro device not found.")
                return False

            target = device.address

        if self.connected and self.client and self.client.is_connected:
            if self.device_address == target:
                return True

            await self.disconnect()

        try:
            logger.info("Connecting to %s...", target)

            self.client = BleakClient(
                target,
                timeout=BLUETOOTH_CONFIG.CONNECTION_TIMEOUT,
            )

            await self.client.connect()

            self.connected = self.client.is_connected
            self.device_address = target if self.connected else None

            if self.connected:
                logger.info("Bluetooth connection successful.")
                return True

            logger.error("Bluetooth connection failed.")
            return False

        except Exception:
            self.connected = False
            self.device_address = None
            self.client = None
            logger.exception("Bluetooth connection error.")
            return False

    async def disconnect(self):
        """Disconnect from the connected device."""

        if self.client is not None:
            try:
                if self.client.is_connected:
                    await self.client.disconnect()

                logger.info("Bluetooth device disconnected.")

            except Exception:
                logger.exception("Error while disconnecting.")

            finally:
                self.connected = False
                self.device_address = None
                self.client = None

    def is_connected(self) -> bool:
        return (
            self.client is not None
            and self.client.is_connected
        )

    async def read_characteristic(
        self,
        characteristic_uuid: Optional[str] = None,
    ) -> bytes:
        """Read raw bytes from a BLE characteristic."""

        if not self.is_connected():
            raise ConnectionError("Bluetooth device is not connected.")

        uuid = (
            characteristic_uuid
            or BLUETOOTH_CONFIG.READ_CHARACTERISTIC_UUID
        )

        if uuid == "00000000-0000-0000-0000-000000000001":
            raise ValueError(
                "Configure the actual read characteristic UUID first."
            )

        return await self.client.read_gatt_char(uuid)

    @staticmethod
    def decode_sensor_payload(payload: bytes) -> dict:
        """Decode JSON sensor data received over BLE."""

        try:
            decoded = payload.decode("utf-8").strip()
            data = json.loads(decoded)

            if not isinstance(data, dict):
                raise ValueError("Sensor payload must be a JSON object.")

            aliases = {
                "temp": "temperature",
                "temperature": "temperature",
                "humidity": "humidity",
                "pm2_5": "pm25",
                "pm2.5": "pm25",
                "pm25": "pm25",
                "pm10": "pm10",
            }

            normalized = {}

            for key, value in data.items():
                field = aliases.get(str(key).casefold())

                if field:
                    normalized[field] = safe_float(value)

            valid, errors = validate_sensor_reading(normalized)

            if not valid:
                raise ValueError(
                    "Invalid sensor payload: " + "; ".join(errors)
                )

            return {
                **normalized,
                "timestamp": timestamp_string(),
            }

        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(
                "BLE payload must contain valid UTF-8 JSON."
            ) from exc

    async def read_sensor_data(self) -> dict:
        """Read and validate the current sensor reading."""

        raw_data = await self.read_characteristic()

        return self.decode_sensor_payload(raw_data)

    async def start_notifications(
        self,
        callback: Callable[[dict], Any],
        characteristic_uuid: Optional[str] = None,
    ):
        """Subscribe to live sensor notifications."""

        if not self.is_connected():
            raise ConnectionError("Bluetooth device is not connected.")

        uuid = (
            characteristic_uuid
            or BLUETOOTH_CONFIG.NOTIFY_CHARACTERISTIC_UUID
        )

        if uuid == "00000000-0000-0000-0000-000000000002":
            raise ValueError(
                "Configure the actual notification characteristic UUID first."
            )

        def notification_handler(sender, data: bytearray):
            try:
                reading = self.decode_sensor_payload(bytes(data))
                callback(reading)

            except Exception:
                logger.exception("Could not process BLE notification.")

        await self.client.start_notify(
            uuid,
            notification_handler,
        )

        logger.info("BLE notifications started.")

    async def stop_notifications(
        self,
        characteristic_uuid: Optional[str] = None,
    ):
        """Stop receiving live notifications."""

        if not self.is_connected():
            return

        uuid = (
            characteristic_uuid
            or BLUETOOTH_CONFIG.NOTIFY_CHARACTERISTIC_UUID
        )

        await self.client.stop_notify(uuid)

        logger.info("BLE notifications stopped.")

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        await self.disconnect()
