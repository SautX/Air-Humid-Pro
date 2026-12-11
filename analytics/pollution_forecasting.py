
import numpy as np
import pandas as pd

from sklearn.linear_model import LinearRegression

from analytics.data_processing import SENSOR_COLUMNS


class PollutionForecaster:
    """Basic trend-based sensor forecasting."""

    def __init__(self):
        self.models = {}
        self.training_metadata = {}

    def prepare_data(
        self,
        dataframe: pd.DataFrame,
        target: str,
    ):
        if target not in SENSOR_COLUMNS:
            raise ValueError(f"Unsupported target: {target}")

        if "timestamp" not in dataframe.columns:
            raise ValueError("Timestamp column is required.")

        if target not in dataframe.columns:
            raise ValueError(f"Missing column: {target}")

        df = dataframe[["timestamp", target]].copy()

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce",
            utc=True,
        )

        df[target] = pd.to_numeric(
            df[target],
            errors="coerce",
        )

        df = df.dropna()
        df = df.sort_values("timestamp")

        # Convert timestamps into elapsed hours.
        elapsed_hours = (
            df["timestamp"] - df["timestamp"].min()
        ).dt.total_seconds() / 3600

        X = elapsed_hours.to_numpy().reshape(-1, 1)
        y = df[target].to_numpy()

        return X, y, df["timestamp"].iloc[0]

    def train(
        self,
        dataframe: pd.DataFrame,
        target: str = "pm25",
    ) -> dict:
        """Train a linear regression model."""

        X, y, start_time = self.prepare_data(
            dataframe,
            target,
        )

        if len(X) < 3:
            raise ValueError(
                "At least three valid readings are required."
            )

        model = LinearRegression()
        model.fit(X, y)

        predictions = model.predict(X)

        mae = float(np.mean(np.abs(y - predictions)))

        self.models[target] = model

        self.training_metadata[target] = {
            "start_time": start_time,
            "sample_count": len(X),
            "mae": round(mae, 3),
        }

        return {
            "target": target,
            "samples": len(X),
            "mean_absolute_error": round(mae, 3),
            "model": "Linear Regression",
        }

    def predict(
        self,
        hours_ahead: int = 1,
        target: str = "pm25",
    ) -> float:
        """Predict a value using the trained model."""

        if target not in self.models:
            raise ValueError(
                f"No trained model found for {target}."
            )

        if hours_ahead < 0:
            raise ValueError("hours_ahead cannot be negative.")

        metadata = self.training_metadata[target]

        X_future = np.array([[hours_ahead]], dtype=float)

        # The model was trained on elapsed hours from the first
        # timestamp, so the future input must use that same scale.
        model = self.models[target]

        training_end = metadata["training_end_hours"]

        prediction = model.predict(
            np.array([[training_end + hours_ahead]])
        )[0]

        if target == "humidity":
            prediction = np.clip(prediction, 0, 100)

        elif target == "temperature":
            prediction = np.clip(prediction, -50, 100)

        else:
            prediction = max(0, prediction)

        return round(float(prediction), 2)

    def forecast(
        self,
        dataframe: pd.DataFrame,
        target: str = "pm25",
        periods: int = 6,
        interval_hours: int = 1,
    ) -> pd.DataFrame:
        """Train a model and produce future predictions."""

        if periods <= 0 or interval_hours <= 0:
            raise ValueError("Periods and interval must be positive.")

        X, y, start_time = self.prepare_data(
            dataframe,
            target,
        )

        if len(X) < 3:
            raise ValueError(
                "At least three valid readings are required."
            )

        model = LinearRegression()
        model.fit(X, y)

        training_end_hours = float(X[-1][0])

        self.models[target] = model

        self.training_metadata[target] = {
            "start_time": start_time,
            "training_end_hours": training_end_hours,
            "sample_count": len(X),
            "mae": round(
                float(np.mean(np.abs(y - model.predict(X)))),
                3,
            ),
        }

        future_hours = (
            training_end_hours
            + np.arange(1, periods + 1) * interval_hours
        )

        predictions = model.predict(
            future_hours.reshape(-1, 1)
        )

        if target == "humidity":
            predictions = np.clip(predictions, 0, 100)

        elif target == "temperature":
            predictions = np.clip(predictions, -50, 100)

        else:
            predictions = np.maximum(predictions, 0)

        future_timestamps = [
            start_time
            + pd.Timedelta(hours=float(hour))
            for hour in future_hours
        ]

        return pd.DataFrame({
            "timestamp": future_timestamps,
            "parameter": target,
            "predicted_value": np.round(predictions, 2),
            "forecast_type": "TREND_ESTIMATE",
        })


def forecast_pollution(
    dataframe: pd.DataFrame,
    parameter: str = "pm25",
    periods: int = 6,
    interval_hours: int = 1,
) -> pd.DataFrame:
    forecaster = PollutionForecaster()

    return forecaster.forecast(
        dataframe=dataframe,
        target=parameter,
        periods=periods,
        interval_hours=interval_hours,
    )
