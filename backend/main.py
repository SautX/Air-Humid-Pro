
"""
Air Humid Pro - Main FastAPI Application
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database.database import init_db
from backend.config import settings

from backend.routes import (
    readings,
    devices,
    locations,
    health,
    analytics,
    reports,
    notifications,
    gateway
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()

    print(
        "Air Humid Pro database initialized."
    )

    yield

    print(
        "Air Humid Pro API shutting down."
    )


# ==========================================
# CREATE APPLICATION FIRST
# ==========================================

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    lifespan=lifespan
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# REGISTER EXISTING API ROUTES
# ==========================================

app.include_router(readings.router)
app.include_router(devices.router)
app.include_router(locations.router)
app.include_router(health.router)
app.include_router(analytics.router)
app.include_router(reports.router)
app.include_router(notifications.router)


# ==========================================
# HARDWARE GATEWAY ROUTE
# ==========================================

app.include_router(
    gateway.router,
    prefix="/api"
)


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "application": "Air Humid Pro",
        "version": settings.APP_VERSION,
        "status": "Running",
        "message": "Welcome to Air Humid Pro API"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/api/health-check")
def health_check():

    return {
        "status": "Online",
        "application": "Air Humid Pro"
    }
