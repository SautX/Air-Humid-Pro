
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
    notifications
)


init_db()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Register all API routers

app.include_router(readings.router)
app.include_router(devices.router)
app.include_router(locations.router)
app.include_router(health.router)
app.include_router(analytics.router)
app.include_router(reports.router)
app.include_router(notifications.router)


@app.get("/")
def home():

    return {
        "application": "Air Humid Pro",
        "version": "1.0.0",
        "status": "Running",
        "message": "Welcome to Air Humid Pro API"
    }


@app.get("/api/health-check")
def health_check():

    return {
        "status": "Online",
        "application": "Air Humid Pro"
    }
@app.on_event("startup")
async def startup_event():

    init_db()

    print("Air Humid Pro database initialized.")
