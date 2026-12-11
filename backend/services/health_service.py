
class HealthService:
    """Air Humid Pro health recommendation engine."""

    HEALTH_GUIDANCE = {

        "Good": {
            "warning": "Low",
            "recommendation": (
                "Air quality is satisfactory. "
                "Normal outdoor activities are suitable."
            ),
            "sensitive_groups": (
                "No special precautions generally required."
            )
        },

        "Satisfactory": {
            "warning": "Low",
            "recommendation": (
                "Air quality is generally acceptable. "
                "Monitor symptoms if sensitive to pollution."
            ),
            "sensitive_groups": (
                "Sensitive individuals should take precautions."
            )
        },

        "Moderate": {
            "warning": "Moderate",
            "recommendation": (
                "Sensitive individuals should reduce "
                "prolonged outdoor exposure."
            ),
            "sensitive_groups": (
                "Children, older adults and people with "
                "respiratory or heart conditions."
            )
        },

        "Poor": {
            "warning": "High",
            "recommendation": (
                "Reduce prolonged outdoor exposure and "
                "avoid strenuous outdoor activities."
            ),
            "sensitive_groups": (
                "Sensitive individuals should minimize exposure."
            )
        },

        "Very Poor": {
            "warning": "Very High",
            "recommendation": (
                "Avoid prolonged outdoor exposure. "
                "Follow public-health recommendations."
            ),
            "sensitive_groups": (
                "Sensitive individuals should avoid "
                "outdoor exertion."
            )
        },

        "Severe": {
            "warning": "Critical",
            "recommendation": (
                "Minimize outdoor exposure and follow "
                "official public-health advisories."
            ),
            "sensitive_groups": (
                "Everyone should take precautions."
            )
        }
    }

    def get_recommendation(self, aqi):

        if not isinstance(aqi, int) or not 0 <= aqi <= 500:
            raise ValueError(
                "AQI must be an integer between 0 and 500"
            )

        if aqi <= 50:
            category = "Good"

        elif aqi <= 100:
            category = "Satisfactory"

        elif aqi <= 200:
            category = "Moderate"

        elif aqi <= 300:
            category = "Poor"

        elif aqi <= 400:
            category = "Very Poor"

        else:
            category = "Severe"

        guidance = self.HEALTH_GUIDANCE[category]

        return {

            "aqi": aqi,

            "category": category,

            "warning_level": guidance["warning"],

            "recommendation": guidance["recommendation"],

            "sensitive_groups": guidance["sensitive_groups"],

            "disclaimer": (
                "General public-health guidance, "
                "not an individual medical diagnosis."
            )
        }

    def get_all_categories(self):

        return self.HEALTH_GUIDANCE.copy()


health_service = HealthService()
