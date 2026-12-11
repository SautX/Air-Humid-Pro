from datetime import datetime, timezone
from threading import Lock


class DeviceManager:
    def __init__(self):
        self.devices = {}
        self.lock = Lock()

    def register_device(self, device_id, device_type, connection):
        with self.lock:
            self.devices[device_id] = {
                "device_id": device_id,
                "device_type": device_type,
                "connection": connection,
                "status": "connected",
                "last_seen": self._now()
            }

    def update_status(self, device_id, status):
        with self.lock:
            if device_id in self.devices:
                self.devices[device_id]["status"] = status
                self.devices[device_id]["last_seen"] = self._now()

    def get_device(self, device_id):
        with self.lock:
            return self.devices.get(device_id)

    def get_all_devices(self):
        with self.lock:
            return list(self.devices.values())

    @staticmethod
    def _now():
        return datetime.now(timezone.utc).isoformat()


device_manager = DeviceManager()