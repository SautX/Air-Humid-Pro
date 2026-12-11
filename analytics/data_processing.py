
import numpy as np
import pandas as pd

from pathlib import Path
from typing import Optional

from utils.validators import validate_sensor_reading


SENSOR_COLUMNS = [
    "temperature",
    "humidity",
    "pm25",
    "pm10",
]


def load_sensor_data(filepath: str | Path) -> pd.DataFrame:
    """Load sensor readings from a CSV file."""

    path = Path(filepath)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    return pd.read_csv(path)


def validate_dataframe(
    dataframe: pd.DataFrame,
) -> tuple[bool, list[str]]:
    """Check that required sensor columns exist and contain valid values."""

    errors = []

    if not isinstance(dataframe, pd.DataFrame):
        return False, ["Input must be a Pandas DataFrame."]

    for column in SENSOR_COLUMNS:
        if column not in dataframe.columns:
            errors.append(f"Missing column: {column}")

    if errors:
        return False, errors

    for index, row in dataframe.iterrows():
        reading = {
            column: row[column]
            for column in SENSOR_COLUMNS
        }

        valid, row_errors = validate_sensor_reading(reading)

        if not valid:
            errors.extend(
                [f"Row {index}: {error}" for error in row_errors]
            )

    return len(errors) == 0, errors


def clean_sensor_data(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Clean and normalize sensor readings."""

    df = dataframe.copy()

    for column in SENSOR_COLUMNS:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna(subset=SENSOR_COLUMNS)

    df = df[
        df["temperature"].between(-50, 100)
        & df["humidity"].between(0, 100)
        & (df["pm25"] >= 0)
        & (df["pm10"] >= 0)
    ]

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce",
            utc=True,
        )

        df = df.dropna(subset=["timestamp"])
        df = df.sort_values("timestamp")

    return df.reset_index(drop=True)


def add_time_features(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Extract time-related features from timestamps."""

    if "timestamp" not in dataframe.columns:
        raise ValueError("Dataset must contain timestamp column.")

    df = dataframe.copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce",
        utc=True,
    )

    df = df.dropna(subset=["timestamp"])

    local_time = df["timestamp"].dt.tz_convert("Asia/Kolkata")

    df["date"] = local_time.dt.date
    df["hour"] = local_time.dt.hour
    df["day"] = local_time.dt.day_name()
    df["month"] = local_time.dt.month
    df["year"] = local_time.dt.year

    return df


def calculate_statistics(dataframe: pd.DataFrame) -> dict:
    """Calculate basic statistics for sensor measurements."""

    df = clean_sensor_data(dataframe)

    return {
        column: {
            "mean": round(float(df[column].mean()), 2),
            "minimum": round(float(df[column].min()), 2),
            "maximum": round(float(df[column].max()), 2),
            "median": round(float(df[column].median()), 2),
            "standard_deviation": round(
                float(df[column].std()) if len(df) > 1 else 0.0,
                2,
            ),
        }
        for column in SENSOR_COLUMNS
    }


def resample_sensor_data(
    dataframe: pd.DataFrame,
    frequency: str = "1h",
) -> pd.DataFrame:
    """Aggregate sensor measurements over time."""

    df = clean_sensor_data(dataframe)

    if "timestamp" not in df.columns:
        raise ValueError("Timestamp column is required.")

    if df.empty:
        return df

    df = df.set_index("timestamp")

    result = (
        df[SENSOR_COLUMNS]
        .resample(frequency)
        .mean()
        .dropna(how="all")
        .reset_index()
    )

    return result


def filter_by_date(
    dataframe: pd.DataFrame,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> pd.DataFrame:
    """Filter readings by a date range."""

    if "timestamp" not in dataframe.columns:
        raise ValueError("Timestamp column is required.")

    df = dataframe.copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce",
        utc=True,
    )

    df = df.dropna(subset=["timestamp"])

    if start_date:
        start = pd.to_datetime(start_date, utc=True)
        df = df[df["timestamp"] >= start]

    if end_date:
        end = pd.to_datetime(end_date, utc=True)
        df = df[df["timestamp"] <= end]

    return df.reset_index(drop=True)


def export_processed_data(
    dataframe: pd.DataFrame,
    filepath: str | Path,
) -> Path:
    """Export processed data to CSV."""

    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    dataframe.to_csv(path, index=False)

    return path
