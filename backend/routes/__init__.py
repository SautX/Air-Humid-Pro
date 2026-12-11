"""
Air Humid Pro - API Routes

Contains all FastAPI route modules.
"""

from . import (
    readings,
    devices,
    locations,
    health,
    analytics,
    reports,
    notifications
)

__all__ = [
    "readings",
    "devices",
    "locations",
    "health",
    "analytics",
    "reports",
    "notifications"
]