
from datetime import datetime, timezone
from uuid import uuid4


class NotificationService:
    """Air Humid Pro notification management."""

    def __init__(self):

        self.notifications = []

    def create_notification(
        self,
        title,
        message,
        notification_type="Information"
    ):

        notification = {

            "id": str(uuid4()),

            "title": title,

            "message": message,

            "type": notification_type,

            "is_read": False,

            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

        self.notifications.append(notification)

        return notification

    def generate_aqi_alert(self, aqi):

        if not isinstance(aqi, int) or not 0 <= aqi <= 500:
            raise ValueError("Invalid AQI value")

        if aqi <= 100:
            return None

        if aqi <= 200:

            title = "Moderate AQI Alert"

            message = (
                f"AQI is {aqi}. Sensitive individuals "
                "should take precautions."
            )

        elif aqi <= 300:

            title = "Poor Air Quality Alert"

            message = (
                f"AQI is {aqi}. Reduce prolonged "
                "outdoor exposure."
            )

        elif aqi <= 400:

            title = "Very Poor Air Quality Alert"

            message = (
                f"AQI is {aqi}. Avoid prolonged "
                "outdoor exposure."
            )

        else:

            title = "Severe Pollution Alert"

            message = (
                f"AQI is {aqi}. Minimize outdoor "
                "exposure and follow public-health guidance."
            )

        return self.create_notification(
            title,
            message,
            "AQI Alert"
        )

    def generate_device_alert(self, device_id, status):

        if status.lower() == "disconnected":

            return self.create_notification(

                "Bluetooth Device Disconnected",

                f"Device {device_id} is disconnected.",

                "Device Alert"
            )

        return None

    def get_all_notifications(self):

        return list(
            reversed(self.notifications)
        )

    def get_unread_notifications(self):

        return [
            item for item in self.notifications
            if not item["is_read"]
        ]

    def mark_as_read(self, notification_id):

        for notification in self.notifications:

            if notification["id"] == notification_id:

                notification["is_read"] = True

                return notification

        raise ValueError("Notification not found")

    def delete_notification(self, notification_id):

        for index, notification in enumerate(
            self.notifications
        ):

            if notification["id"] == notification_id:

                return self.notifications.pop(index)

        raise ValueError("Notification not found")

    def clear_notifications(self):

        self.notifications.clear()

        return {
            "success": True,
            "message": "All notifications cleared"
        }


notification_service = NotificationService()
