
class AQIService:
    """Air Humid Pro AQI calculation service."""

    # CPCB concentration and sub-index breakpoints.
    PM25_BREAKPOINTS = [
        (0, 30, 0, 50),
        (31, 60, 51, 100),
        (61, 90, 101, 200),
        (91, 120, 201, 300),
        (121, 250, 301, 400),
        (251, 500, 401, 500)
    ]

    PM10_BREAKPOINTS = [
        (0, 50, 0, 50),
        (51, 100, 51, 100),
        (101, 250, 101, 200),
        (251, 350, 201, 300),
        (351, 430, 301, 400),
        (431, 600, 401, 500)
    ]

    @staticmethod
    def calculate_sub_index(
        concentration,
        breakpoints
    ):

        if concentration is None or concentration < 0:
            raise ValueError(
                "Invalid pollutant concentration"
            )

        for bp_low, bp_high, i_low, i_high in breakpoints:

            if bp_low <= concentration <= bp_high:

                result = (
                    (i_high - i_low)
                    / (bp_high - bp_low)
                ) * (concentration - bp_low) + i_low

                return round(result)

        if concentration > breakpoints[-1][1]:
            return 500

        raise ValueError(
            "Concentration is outside the supported range"
        )

    def calculate_pm25_sub_index(self, pm25):

        return self.calculate_sub_index(
            pm25,
            self.PM25_BREAKPOINTS
        )

    def calculate_pm10_sub_index(self, pm10):

        return self.calculate_sub_index(
            pm10,
            self.PM10_BREAKPOINTS
        )

    @staticmethod
    def get_category(aqi):

        if 0 <= aqi <= 50:
            return "Good"

        elif aqi <= 100:
            return "Satisfactory"

        elif aqi <= 200:
            return "Moderate"

        elif aqi <= 300:
            return "Poor"

        elif aqi <= 400:
            return "Very Poor"

        elif aqi <= 500:
            return "Severe"

        raise ValueError("AQI must be between 0 and 500")

    def calculate_particulate_aqi(
        self,
        pm25=None,
        pm10=None
    ):

        sub_indices = {}

        if pm25 is not None:

            sub_indices["PM2.5"] = (
                self.calculate_pm25_sub_index(pm25)
            )

        if pm10 is not None:

            sub_indices["PM10"] = (
                self.calculate_pm10_sub_index(pm10)
            )

        if not sub_indices:

            raise ValueError(
                "At least one particulate measurement is required"
            )

        overall = max(sub_indices.values())

        return {
            "estimated_particulate_aqi": overall,
            "category": self.get_category(overall),
            "sub_indices": sub_indices,
            "standard": "CPCB particulate breakpoint ranges",
            "is_official_complete_aqi": False
        }


aqi_service = AQIService()
