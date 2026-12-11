
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel


router = APIRouter(
    prefix="/api/notifications",
    tags=["Notifications and Alerts"]
)


class NotificationRequest(BaseModel):

    title: str

    message: str

    notification_type: str = "Information"


notifications = []


@router.post("/create")
def create_notification(
    request: NotificationRequest
):

    notification = {

        "id": str(uuid4()),

        "title": request.title,

        "message": request.message,

        "type": request.notification_type,

        "is_read": False,

        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    notifications.append(notification)

    return {
        "success": True,
        "message": "Notification created",
        "notification": notification
    }


@router.get("/all")
def get_notifications():

    return {
        "total": len(notifications),
        "notifications": list(reversed(notifications))
    }


@router.get("/unread")
def get_unread_notifications():

    unread = [
        item for item in notifications
        if not item["is_read"]
    ]

    return {
        "total_unread": len(unread),
        "notifications": unread
    }


@router.patch("/{notification_id}/read")
def mark_notification_read(notification_id: str):

    for notification in notifications:

        if notification["id"] == notification_id:

            notification["is_read"] = True

            return {
                "success": True,
                "message": "Notification marked as read",
                "notification": notification
            }

    raise HTTPException(
        status_code=404,
        detail="Notification not found"
    )


@router.delete("/{notification_id}")
def delete_notification(notification_id: str):

    for index, notification in enumerate(notifications):

        if notification["id"] == notification_id:

            notifications.pop(index)

            return {
                "success": True,
                "message": "Notification deleted"
            }

    raise HTTPException(
        status_code=404,
        detail="Notification not found"
    )


@router.delete("/clear/all")
def clear_notifications():

    notifications.clear()

    return {
        "success": True,
        "message": "All notifications cleared"
    }
