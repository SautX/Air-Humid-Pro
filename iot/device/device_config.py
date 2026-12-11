
from dataclasses import dataclass


@dataclass(frozen=True)
class DeviceConfig:
    DEVICE_ID: str = "AIR-HUMID-001"
    DEVICE_NAME: str = "Air Humid Pro Sensor"

    MANUFACTURER: str = "Air Humid Pro"
    FIRMWARE_VERSION: str = "1.0.0"

    CONNECTION_TYPE: str = "BLE"

    # Replace with the actual hardware details.
    BLUETOOTH_DEVICE_NAME: str = "AIR-HUMID"
    BLUETOOTH_ADDRESS: str = ""

    # Backend API
    API_BASE_URL: str = "http://127.0.0.1:8000"
    READING_ENDPOINT: str = "/api/readings/"

    # Data transmission
    TRANSMISSION_INTERVAL: int = 5
    REQUEST_TIMEOUT: float = 10.0

    # Measurement units
    TEMPERATURE_UNIT: str = "C"
    HUMIDITY_UNIT: str = "%"

    # Sensor configuration
    ENABLE_PM1: bool = True
    ENABLE_PM25: bool = True
    ENABLE_PM10: bool = True
    ENABLE_TEMPERATURE: bool = True
    ENABLE_HUMIDITY: bool = True


DEVICE_CONFIG = DeviceConfig()


def get_device_config() -> DeviceConfig:
    return DEVICE_CONFIG


def get_device_information() -> dict:
    return {
        "device_id": DEVICE_CONFIG.DEVICE_ID,
        "device_name": DEVICE_CONFIG.DEVICE_NAME,
        "manufacturer": DEVICE_CONFIG.MANUFACTURER,
        "firmware_version": DEVICE_CONFIG.FIRMWARE_VERSION,
        "connection_type": DEVICE_CONFIG.CONNECTION_TYPE,
    }
