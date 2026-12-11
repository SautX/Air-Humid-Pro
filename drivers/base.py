from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any

class SensorDriver(ABC):

    device_type = "unknown"

    @abstractmethod
    def read(self) -> dict[str, Any]:
        """Read actual sensor values."""
        raise NotImplementedError

    def record(
        self,
        device_id: str,
        values: dict[str, Any]
    ) -> dict[str, Any]:

        return {
            "device_id": device_id,
            "device_type": self.device_type,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "source": "hardware",
            "values": values
        }