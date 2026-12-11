
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field


router = APIRouter(
    prefix="/api/health",
    tags=["Health Advisory"]
)


class AQIRequest(BaseModel):

    aqi: int = Field(
        ge=0,
        le=500
    )


def generate_health_advice(aqi: int):

    if aqi <= 50:

        return {
            "category": "Good",
            "warning_level": "Low",
            "recommendation": (
                "Air quality is satisfactory. "
                "Normal outdoor activities are suitable."
            )
        }

    elif aqi <= 100:

        return {
            "category": "Satisfactory",
            "warning_level": "Low",
            "recommendation": (
                "Air quality is generally acceptable. "
                "Sensitive individuals should take precautions."
            )
        }

    elif aqi <= 200:

        return {
            "category": "Moderate",
            "warning_level": "Moderate",
            "recommendation": (
                "Sensitive individuals should reduce "
                "prolonged outdoor exposure."
            )
        }

    elif aqi <= 300:

        return {
            "category": "Poor",
            "warning_level": "High",
            "recommendation": (
                "Reduce prolonged outdoor exposure "
                "and avoid strenuous outdoor activities."
            )
        }

    elif aqi <= 400:

        return {
            "category": "Very Poor",
            "warning_level": "Very High",
            "recommendation": (
                "Avoid prolonged outdoor exposure "
                "and follow public-health guidance."
            )
        }

    else:

        return {
            "category": "Severe",
            "warning_level": "Critical",
            "recommendation": (
                "Minimize outdoor exposure and "
                "follow official health advisories."
            )
        }


@router.post("/recommendation")
def get_recommendation(request: AQIRequest):

    advice = generate_health_advice(request.aqi)

    return {
        "success": True,
        "aqi": request.aqi,
        **advice
    }


@router.get("/categories")
def get_aqi_categories():

    return {
        "categories": [
            {"range": "0-50", "category": "Good"},
            {"range": "51-100", "category": "Satisfactory"},
            {"range": "101-200", "category": "Moderate"},
            {"range": "201-300", "category": "Poor"},
            {"range": "301-400", "category": "Very Poor"},
            {"range": "401-500", "category": "Severe"}
        ]
    }
