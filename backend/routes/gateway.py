
import secrets

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException
)
from sqlalchemy.orm import Session

from backend.config import settings
from backend.database.database import get_db
from backend.services.hardware_service import (
    process_hardware_reading
)


router = APIRouter(
    prefix="/gateway",
    tags=["Hardware Gateway"]
)


# ==========================================
# GATEWAY TOKEN AUTHENTICATION
# ==========================================

def verify_gateway_token(authorization: str | None):

    expected = settings.AIRHUMID_GATEWAY_TOKEN

    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Gateway token is not configured."
        )

    supplied = ""

    if authorization and authorization.startswith("Bearer "):
        supplied = authorization[7:].strip()

    if not secrets.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=401,
            detail="Invalid gateway authentication token."
        )


# ==========================================
# GATEWAY HEALTH CHECK
# ==========================================

@router.get("/health")
def gateway_health():

    return {
        "status": "online",
        "service": "Air Humid Pro Hardware Gateway"
    }


# ==========================================
# RECEIVE HARDWARE SENSOR READINGS
# ==========================================

@router.post("/readings")
def receive_hardware_reading(
    data: dict,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db)
):

    # Verify gateway authentication
    verify_gateway_token(authorization)

    try:

        # Process and save hardware reading
        result = process_hardware_reading(
            db,
            data
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception as error:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to process hardware reading: {str(error)}"
        )
