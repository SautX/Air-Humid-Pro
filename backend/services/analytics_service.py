
import pandas as pd
import numpy as np


class AnalyticsService:
    """Air Humid Pro data analytics engine."""

    NUMERIC_COLUMNS = [
        "pm1",
        "pm25",
        "pm10",
        "temperature",
        "humidity",
        "aqi"
    ]

    def create_dataframe(self, readings):

        if not readings:
            return pd.DataFrame()

        return pd.DataFrame(readings)

    def calculate_statistics(self, readings):

        df = self.create_dataframe(readings)

        if df.empty:

            return {
                "total_readings": 0,
                "statistics": {}
            }

        statistics = {}

        for column in self.NUMERIC_COLUMNS:

            if column not in df.columns:
                continue

            values = pd.to_numeric(
                df[column],
                errors="coerce"
            ).dropna()

            if values.empty:
                continue

            statistics[column] = {

                "average": round(
                    float(values.mean()), 2
                ),

                "minimum": round(
                    float(values.min()), 2
                ),

                "maximum": round(
                    float(values.max()), 2
                ),

                "standard_deviation": round(
                    float(values.std()), 2
                ) if len(values) > 1 else 0.0
            }

        return {

            "total_readings": len(df),

            "statistics": statistics
        }

    def get_pollution_trends(self, readings):

        df = self.create_dataframe(readings)

        if df.empty:
            return []

        columns = [
            "timestamp",
            "pm25",
            "pm10",
            "aqi"
        ]

        available = [
            col for col in columns
            if col in df.columns
        ]

        return df[available].replace(
            {np.nan: None}
        ).to_dict(orient="records")

    def get_environment_summary(self, readings):

        df = self.create_dataframe(readings)

        if df.empty:
            return {}

        result = {}

        for column in ["temperature", "humidity"]:

            if column in df.columns:

                values = pd.to_numeric(
                    df[column],
                    errors="coerce"
                ).dropna()

                if not values.empty:

                    result[column] = {
                        "average": round(
                            float(values.mean()), 2
                        ),
                        "minimum": float(values.min()),
                        "maximum": float(values.max())
                    }

        return result

    def detect_missing_values(self, readings):

        df = self.create_dataframe(readings)

        if df.empty:
            return {}

        return df.isnull().sum().to_dict()


analytics_service = AnalyticsService()
