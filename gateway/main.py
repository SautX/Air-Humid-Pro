
"""
AIR HUMID PRO - LOCAL HARDWARE GATEWAY
======================================

Responsibilities:
1. Discover USB Serial devices.
2. Connect to ESP32 / ESP32-S3 / Arduino.
3. Read JSON sensor measurements.
4. Normalize sensor data.
5. Forward real hardware readings to the backend.
6. Authenticate requests using a gateway token.
7. Handle connection errors and reconnect.
8. Maintain device connection information.

Run:
    python -m gateway.main

Expected ESP32/Arduino JSON:
{
    "device_id": "esp32-room-1",
    "device_name": "Room Sensor",
    "device_type": "BME280",
    "temperature_c": 24.6,
    "humidity_pct": 51.2,
    "pressure_hpa": 1012.5,
    "pm1": 5.2,
    "pm25": 12.5,
    "pm10": 20.4
}
"""

import os
import sys
import time
import logging
import requests

from datetime import datetime, timezone
from typing import Optional

from gateway.usb_serial import (
    discover_serial_ports,
    read_serial
)

from gateway.device_manager import device_manager


# ==========================================================
# 1. LOGGING CONFIGURATION
# ==========================================================

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    ),
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("AirHumidProGateway")


# ==========================================================
# 2. ENVIRONMENT CONFIGURATION
# ==========================================================

API_URL = os.getenv(
    "AIRHUMID_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

GATEWAY_TOKEN = os.getenv(
    "AIRHUMID_GATEWAY_TOKEN",
    ""
)

SERIAL_PORT = os.getenv(
    "SERIAL_PORT",
    ""
)

SERIAL_BAUDRATE = int(
    os.getenv(
        "SERIAL_BAUDRATE",
        "115200"
    )
)

SERIAL_TIMEOUT = float(
    os.getenv(
        "SERIAL_TIMEOUT",
        "2"
    )
)

RECONNECT_DELAY = int(
    os.getenv(
        "GATEWAY_RECONNECT_DELAY",
        "5"
    )
)

REQUEST_TIMEOUT = int(
    os.getenv(
        "GATEWAY_REQUEST_TIMEOUT",
        "15"
    )
)

BACKEND_ENDPOINT = (
    f"{API_URL}/api/gateway/readings"
)


# ==========================================================
# 3. GATEWAY STATE
# ==========================================================

gateway_running = True

gateway_statistics = {
    "readings_received": 0,
    "readings_sent": 0,
    "readings_failed": 0,
    "connection_attempts": 0,
    "last_successful_upload": None
}


# ==========================================================
# 4. BACKEND CONNECTION
# ==========================================================

def check_backend_connection() -> bool:
    """
    Check whether the backend gateway health endpoint responds.
    """

    health_url = (
        f"{API_URL}/api/gateway/health"
    )

    try:

        response = requests.get(
            health_url,
            timeout=5
        )

        response.raise_for_status()

        logger.info(
            "Backend connection successful."
        )

        return True

    except requests.RequestException as error:

        logger.error(
            "Backend connection failed: %s",
            error
        )

        return False


# ==========================================================
# 5. AUTHENTICATION HEADERS
# ==========================================================

def get_auth_headers() -> dict:
    """
    Generate secure gateway authentication headers.
    """

    if not GATEWAY_TOKEN:

        raise RuntimeError(
            "AIRHUMID_GATEWAY_TOKEN is not configured."
        )

    return {
        "Authorization": (
            f"Bearer {GATEWAY_TOKEN}"
        ),
        "Content-Type": "application/json"
    }


# ==========================================================
# 6. SENSOR DATA NORMALIZATION
# ==========================================================

def normalize_sensor_reading(
    data: dict,
    connection_type: str = "USB_SERIAL"
) -> dict:
    """
    Convert incoming sensor measurements into the
    field names expected by the Air Humid Pro backend.
    """

    if not isinstance(data, dict):

        raise ValueError(
            "Sensor payload must be a JSON object."
        )

    device_id = data.get("device_id")

    if not device_id:

        raise ValueError(
            "Sensor payload is missing device_id."
        )

    device_id = str(device_id).strip()

    if not device_id:

        raise ValueError(
            "device_id cannot be empty."
        )

    normalized = {
        "device_id": device_id,

        "device_name": data.get(
            "device_name",
            device_id
        ),

        "device_type": data.get(
            "device_type",
            "Unknown"
        ),

        "connection_type": connection_type,

        "source": "hardware",

        "temperature": data.get(
            "temperature",
            data.get("temperature_c")
        ),

        "humidity": data.get(
            "humidity",
            data.get("humidity_pct")
        ),

        "pressure_hpa": data.get(
            "pressure_hpa"
        ),

        "pm1": data.get("pm1"),

        "pm25": data.get(
            "pm25",
            data.get("pm2_5")
        ),

        "pm10": data.get("pm10"),

        "aqi": data.get("aqi"),

        "location": data.get("location"),

        "latitude": data.get("latitude"),

        "longitude": data.get("longitude"),

        "timestamp": data.get(
            "timestamp",
            datetime.now(
                timezone.utc
            ).isoformat()
        )
    }

    # Remove unavailable measurements.
    # This allows humidity-only and temperature-only sensors.
    normalized = {
        key: value
        for key, value in normalized.items()
        if value is not None
    }

    return normalized


# ==========================================================
# 7. BASIC SENSOR VALIDATION
# ==========================================================

def validate_sensor_payload(
    reading: dict
) -> bool:
    """
    Validate available sensor values.

    A device does not need to provide PM measurements
    if it is a temperature/humidity-only device.
    """

    if not reading.get("device_id"):

        raise ValueError(
            "Missing device ID."
        )

    measurement_fields = [
        "temperature",
        "humidity",
        "pm1",
        "pm25",
        "pm10",
        "aqi"
    ]

    available = [
        field
        for field in measurement_fields
        if reading.get(field) is not None
    ]

    if not available:

        raise ValueError(
            "No sensor measurements found."
        )

    for field in [
        "temperature",
        "humidity",
        "pm1",
        "pm25",
        "pm10",
        "aqi"
    ]:

        value = reading.get(field)

        if value is None:
            continue

        try:

            value = float(value)

        except (ValueError, TypeError):

            raise ValueError(
                f"Invalid numeric value: {field}"
            )

        if field in [
            "pm1",
            "pm25",
            "pm10",
            "aqi"
        ] and value < 0:

            raise ValueError(
                f"{field} cannot be negative."
            )

        if field == "humidity":

            if not 0 <= value <= 100:

                raise ValueError(
                    "Humidity must be between 0 and 100."
                )

        if field == "temperature":

            if not -80 <= value <= 100:

                raise ValueError(
                    "Temperature is outside the accepted range."
                )

    return True


# ==========================================================
# 8. SEND READING TO BACKEND
# ==========================================================

def send_to_backend(
    reading: dict
) -> dict:
    """
    Upload a verified hardware reading to the API.
    """

    headers = get_auth_headers()

    response = requests.post(
        BACKEND_ENDPOINT,
        json=reading,
        headers=headers,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    return response.json()


# ==========================================================
# 9. PROCESS SENSOR READING
# ==========================================================

def process_reading(
    data: dict,
    connection_type: str = "USB_SERIAL"
) -> Optional[dict]:
    """
    Complete reading pipeline:

    Sensor
       ↓
    Normalization
       ↓
    Validation
       ↓
    Backend API
       ↓
    Database persistence
    """

    gateway_statistics[
        "readings_received"
    ] += 1

    try:

        reading = normalize_sensor_reading(
            data,
            connection_type
        )

        validate_sensor_payload(
            reading
        )

        device_id = reading["device_id"]

        device_type = reading.get(
            "device_type",
            "Unknown"
        )

        logger.info(
            "Reading received from %s",
            device_id
        )

        result = send_to_backend(
            reading
        )

        gateway_statistics[
            "readings_sent"
        ] += 1

        gateway_statistics[
            "last_successful_upload"
        ] = datetime.now(
            timezone.utc
        ).isoformat()

        device_manager.register_device(
            device_id,
            device_type,
            connection_type
        )

        device_manager.update_status(
            device_id,
            "connected"
        )

        logger.info(
            "Reading uploaded successfully | "
            "Device=%s | Result=%s",
            device_id,
            result
        )

        return result

    except requests.RequestException as error:

        gateway_statistics[
            "readings_failed"
        ] += 1

        logger.error(
            "Backend upload failed: %s",
            error
        )

        return None

    except Exception as error:

        gateway_statistics[
            "readings_failed"
        ] += 1

        logger.exception(
            "Sensor reading processing failed: %s",
            error
        )

        return None


# ==========================================================
# 10. USB SERIAL DEVICE DISCOVERY
# ==========================================================

def discover_usb_devices():

    logger.info(
        "Discovering USB Serial devices..."
    )

    try:

        ports = discover_serial_ports()

        if not ports:

            logger.warning(
                "No USB Serial devices detected."
            )

            return []

        for port in ports:

            logger.info(
                "USB device found | Port=%s | Description=%s",
                port.get("port"),
                port.get("description")
            )

        return ports

    except Exception:

        logger.exception(
            "USB discovery failed."
        )

        return []


# ==========================================================
# 11. USB SERIAL CONNECTION
# ==========================================================

def run_usb_gateway(
    port: str
):
    """
    Read real sensor measurements from one serial port.
    Reconnect after serial disconnection.
    """

    global gateway_running

    while gateway_running:

        gateway_statistics[
            "connection_attempts"
        ] += 1

        logger.info(
            "Connecting to USB device: %s",
            port
        )

        try:

            for data in read_serial(
                port,
                baudrate=SERIAL_BAUDRATE,
                timeout=SERIAL_TIMEOUT
            ):

                if not gateway_running:
                    break

                process_reading(
                    data,
                    connection_type="USB_SERIAL"
                )

        except KeyboardInterrupt:

            logger.info(
                "USB gateway interrupted."
            )

            break

        except Exception as error:

            logger.error(
                "USB connection error: %s",
                error
            )

        if gateway_running:

            logger.warning(
                "Reconnecting in %s seconds...",
                RECONNECT_DELAY
            )

            time.sleep(
                RECONNECT_DELAY
            )


# ==========================================================
# 12. GATEWAY STATISTICS
# ==========================================================

def get_gateway_statistics():

    return {
        **gateway_statistics,
        "active_devices": len(
            device_manager.get_all_devices()
        ),
        "backend_endpoint": BACKEND_ENDPOINT
    }


def print_gateway_statistics():

    logger.info(
        "GATEWAY STATISTICS: %s",
        get_gateway_statistics()
    )


# ==========================================================
# 13. ENVIRONMENT VALIDATION
# ==========================================================

def validate_configuration():

    if not GATEWAY_TOKEN:

        raise RuntimeError(
            "Missing AIRHUMID_GATEWAY_TOKEN."
        )

    if SERIAL_BAUDRATE <= 0:

        raise RuntimeError(
            "SERIAL_BAUDRATE must be positive."
        )

    if RECONNECT_DELAY < 1:

        raise RuntimeError(
            "GATEWAY_RECONNECT_DELAY must be at least 1."
        )

    if not API_URL.startswith(
        ("http://", "https://")
    ):

        raise RuntimeError(
            "AIRHUMID_API_URL must start with http:// or https://."
        )


# ==========================================================
# 14. MAIN GATEWAY APPLICATION
# ==========================================================

def main():

    global gateway_running

    logger.info(
        "========================================"
    )

    logger.info(
        "AIR HUMID PRO HARDWARE GATEWAY"
    )

    logger.info(
        "========================================"
    )

    try:

        validate_configuration()

        logger.info(
            "Backend URL: %s",
            API_URL
        )

        if not check_backend_connection():

            logger.warning(
                "Backend is currently unavailable. "
                "The gateway will retry sensor uploads."
            )

        ports = discover_usb_devices()

        if not ports:

            logger.warning(
                "No USB devices available. "
                "Connect an ESP32 or Arduino first."
            )

            return

        selected_port = SERIAL_PORT

        if not selected_port:

            if len(ports) == 1:

                selected_port = ports[0]["port"]

                logger.info(
                    "Automatically selected: %s",
                    selected_port
                )

            else:

                logger.info(
                    "Multiple serial ports found:"
                )

                for index, port in enumerate(
                    ports,
                    start=1
                ):

                    logger.info(
                        "%s. %s",
                        index,
                        port["port"]
                    )

                raise RuntimeError(
                    "Set SERIAL_PORT to the desired port."
                )

        available_port_names = {
            port["port"]
            for port in ports
        }

        if selected_port not in available_port_names:

            raise RuntimeError(
                f"Selected port {selected_port} was not discovered."
            )

        logger.info(
            "Starting USB Serial Gateway..."
        )

        run_usb_gateway(
            selected_port
        )

    except KeyboardInterrupt:

        logger.info(
            "Gateway shutdown requested."
        )

    except Exception:

        logger.exception(
            "Gateway startup failed."
        )

        raise

    finally:

        gateway_running = False

        print_gateway_statistics()

        logger.info(
            "Air Humid Pro Gateway stopped."
        )


# ==========================================================
# 15. APPLICATION ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    main()
