
import httpx

from datetime import datetime, timezone
from typing import Optional

from iot.device.device_config import DEVICE_CONFIG
from utils.helpers import get_logger


logger = get_logger("AirHumidPro.Transmitter")


class DataTransmitter:
    """Transmit IoT sensor readings to the Air Humid Pro backend."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        endpoint: Optional[str] = None,
        timeout: Optional[float] = None,
    ):
        self.base_url = (
            base_url or DEVICE_CONFIG.API_BASE_URL
        ).rstrip("/")

        self.endpoint = (
            endpoint or DEVICE_CONFIG.READING_ENDPOINT
        )

        self.timeout = timeout or DEVICE_CONFIG.REQUEST_TIMEOUT

        self.last_transmission = None
        self.transmission_count = 0
        self.failure_count = 0

    def prepare_payload(self, reading: dict) -> dict:
        """Add device information and timestamp to a reading."""

        if not isinstance(reading, dict):
            raise ValueError("Reading must be a dictionary.")

        payload = {
            "device_id": DEVICE_CONFIG.DEVICE_ID,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **reading,
        }

        return payload

    async def transmit(self, reading: dict) -> dict:
        """Send one sensor reading to the backend API."""

        payload = self.prepare_payload(reading)

        url = f"{self.base_url}/{self.endpoint.lstrip('/')}"

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:

                response = await client.post(
                    url,
                    json=payload,
                )

                response.raise_for_status()

                self.transmission_count += 1
                self.last_transmission = datetime.now(timezone.utc)

                try:
                    response_data = response.json()
                except ValueError:
                    response_data = {"message": response.text}

                logger.info("Sensor data transmitted successfully.")

                return {
                    "success": True,
                    "status_code": response.status_code,
                    "data": response_data,
                }

        except httpx.HTTPStatusError as error:
            self.failure_count += 1

            logger.error(
                "Backend returned HTTP status %s.",
                error.response.status_code,
            )

            return {
                "success": False,
                "status_code": error.response.status_code,
                "error": str(error),
            }

        except httpx.RequestError as error:
            self.failure_count += 1

            logger.error("Backend connection failed: %s", error)

            return {
                "success": False,
                "error": str(error),
            }

    def get_transmission_statistics(self) -> dict:
        return {
            "successful_transmissions": self.transmission_count,
            "failed_transmissions": self.failure_count,
            "last_transmission": (
                self.last_transmission.isoformat()
                if self.last_transmission
                else None
            ),
        }
