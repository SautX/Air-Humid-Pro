
from dataclasses import dataclass


@dataclass(frozen=True)
class BluetoothConfig:
    # Change these to match your actual IoT device.
    DEVICE_NAME: str = "AIR-HUMID"
    DEVICE_ADDRESS: str = ""

    # Replace with the actual GATT service and characteristic UUIDs.
    SERVICE_UUID: str = "00000000-0000-0000-0000-000000000000"
    READ_CHARACTERISTIC_UUID: str = (
        "00000000-0000-0000-0000-000000000001"
    )
    NOTIFY_CHARACTERISTIC_UUID: str = (
        "00000000-0000-0000-0000-000000000002"
    )

    SCAN_TIMEOUT: float = 10.0
    CONNECTION_TIMEOUT: float = 20.0

    AUTO_RECONNECT: bool = False
    MAX_RECONNECT_ATTEMPTS: int = 3


BLUETOOTH_CONFIG = BluetoothConfig()


def get_bluetooth_config() -> BluetoothConfig:
    return BLUETOOTH_CONFIG
