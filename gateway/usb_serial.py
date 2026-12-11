
"""
Air Humid Pro - USB Serial Hardware Reader

Supports JSON-line communication with:
- ESP32
- ESP32-S3
- Arduino
"""

import json
import logging

import serial
from serial.tools import list_ports


logger = logging.getLogger(__name__)


def discover_serial_ports():

    ports = []

    for port in list_ports.comports():

        ports.append({
            "port": port.device,
            "description": port.description,
            "manufacturer": port.manufacturer,
            "hardware_id": port.hwid
        })

    return ports


def read_serial(
    port,
    baudrate=115200,
    timeout=2.0
):
    """
    Continuously read JSON sensor data from USB Serial.

    Expected format:
    {
        "device_id": "esp32-room-1",
        "temperature_c": 24.6,
        "humidity_pct": 51.2
    }
    """

    with serial.Serial(
        port=port,
        baudrate=baudrate,
        timeout=timeout
    ) as connection:

        logger.info(
            "Serial connected: %s",
            port
        )

        while True:

            line = connection.readline().decode(
                "utf-8",
                errors="replace"
            ).strip()

            if not line:
                continue

            try:

                data = json.loads(line)

                if not isinstance(data, dict):
                    continue

                if not data.get("device_id"):
                    logger.warning(
                        "Ignoring JSON without device_id."
                    )
                    continue

                yield data

            except json.JSONDecodeError:

                logger.warning(
                    "Invalid JSON received: %s",
                    line[:150]
                )

                continue
