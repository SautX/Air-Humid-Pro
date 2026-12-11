
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from backend.database.models import (
    SensorReading,
    Device,
    Location,
    User,
    Notification
)


# ======================================
# 1. SENSOR READING OPERATIONS
# ======================================

def create_sensor_reading(
    db: Session,
    reading_data: dict
):

    reading = SensorReading(**reading_data)

    db.add(reading)

    db.commit()

    db.refresh(reading)

    return reading


def get_latest_reading(db: Session):

    return (
        db.query(SensorReading)
        .order_by(SensorReading.timestamp.desc())
        .first()
    )


def get_all_readings(
    db: Session,
    limit: int = 100,
    device_id: str = None
):

    query = db.query(SensorReading)

    if device_id:

        query = query.filter(
            SensorReading.device_id == device_id
        )

    return (
        query.order_by(SensorReading.timestamp.desc())
        .limit(limit)
        .all()
    )


def get_device_readings(
    db: Session,
    device_id: str
):

    return (
        db.query(SensorReading)
        .filter(
            SensorReading.device_id == device_id
        )
        .order_by(SensorReading.timestamp.desc())
        .all()
    )


def delete_sensor_reading(
    db: Session,
    reading_id: int
):

    reading = db.query(
        SensorReading
    ).filter(
        SensorReading.id == reading_id
    ).first()

    if not reading:
        return False

    db.delete(reading)

    db.commit()

    return True


# ======================================
# 2. DEVICE OPERATIONS
# ======================================

def register_device(
    db: Session,
    device_data: dict
):

    existing = db.query(Device).filter(
        Device.device_id == device_data["device_id"]
    ).first()

    if existing:
        return existing

    device = Device(**device_data)

    db.add(device)

    db.commit()

    db.refresh(device)

    return device


def get_device(
    db: Session,
    device_id: str
):

    return db.query(Device).filter(
        Device.device_id == device_id
    ).first()


def get_all_devices(db: Session):

    return db.query(Device).all()


def update_device_status(
    db: Session,
    device_id: str,
    is_connected: bool
):

    device = get_device(db, device_id)

    if not device:
        return None

    device.is_connected = is_connected

    device.status = (
        "Connected" if is_connected else "Offline"
    )

    if is_connected:

        device.last_connected = datetime.now(
            timezone.utc
        )

    db.commit()

    db.refresh(device)

    return device


def delete_device(
    db: Session,
    device_id: str
):

    device = get_device(db, device_id)

    if not device:
        return False

    db.delete(device)

    db.commit()

    return True


# ======================================
# 3. LOCATION OPERATIONS
# ======================================

def create_location(
    db: Session,
    location_data: dict
):

    existing = db.query(Location).filter(
        Location.location_name == location_data["location_name"]
    ).first()

    if existing:
        return existing

    location = Location(**location_data)

    db.add(location)

    db.commit()

    db.refresh(location)

    return location


def get_all_locations(db: Session):

    return db.query(Location).all()


def get_location(
    db: Session,
    location_name: str
):

    return db.query(Location).filter(
        Location.location_name == location_name
    ).first()


def update_location_aqi(
    db: Session,
    location_name: str,
    aqi: int
):

    location = get_location(db, location_name)

    if not location:
        return None

    location.aqi = aqi

    db.commit()

    db.refresh(location)

    return location


def delete_location(
    db: Session,
    location_name: str
):

    location = get_location(db, location_name)

    if not location:
        return False

    db.delete(location)

    db.commit()

    return True


# ======================================
# 4. USER OPERATIONS
# ======================================

def create_user(
    db: Session,
    user_data: dict
):

    user = User(**user_data)

    db.add(user)

    db.commit()

    db.refresh(user)

    return user


def get_user_by_email(
    db: Session,
    email: str
):

    return db.query(User).filter(
        User.email == email
    ).first()


def get_user_by_username(
    db: Session,
    username: str
):

    return db.query(User).filter(
        User.username == username
    ).first()


# ======================================
# 5. NOTIFICATION OPERATIONS
# ======================================

def create_notification(
    db: Session,
    title: str,
    message: str,
    notification_type: str = "Information"
):

    notification = Notification(

        notification_id=str(uuid4()),

        title=title,

        message=message,

        notification_type=notification_type,

        is_read=False
    )

    db.add(notification)

    db.commit()

    db.refresh(notification)

    return notification


def get_all_notifications(db: Session):

    return (
        db.query(Notification)
        .order_by(Notification.created_at.desc())
        .all()
    )


def get_unread_notifications(db: Session):

    return db.query(Notification).filter(
        Notification.is_read.is_(False)
    ).all()


def mark_notification_read(
    db: Session,
    notification_id: str
):

    notification = db.query(Notification).filter(
        Notification.notification_id == notification_id
    ).first()

    if not notification:
        return None

    notification.is_read = True

    db.commit()

    db.refresh(notification)

    return notification


def delete_notification(
    db: Session,
    notification_id: str
):

    notification = db.query(Notification).filter(
        Notification.notification_id == notification_id
    ).first()

    if not notification:
        return False

    db.delete(notification)

    db.commit()

    return True
