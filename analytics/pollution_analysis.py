
from typing import Optional


# CPCB particulate matter breakpoint ranges.
# Each entry: (concentration lower, concentration upper,
#              index lower, index upper)

PM25_BREAKPOINTS = [
    (0, 30, 0, 50),
    (30, 60, 50, 100),
    (60, 90, 100, 200),
    (90, 120, 200, 300),
    (120, 250, 300, 400),
    (250, 500, 400, 500),
]

PM10_BREAKPOINTS = [
    (0, 50, 0, 50),
    (50, 100, 50, 100),
    (100, 250, 100, 200),
    (250, 350, 200, 300),
    (350, 430, 300, 400),
    (430, 600, 400, 500),
]


def calculate_sub_index(
    concentration: float,
    breakpoints: list,
) -> Optional[float]:
    """Calculate an interpolated particulate sub-index."""

    if isinstance(concentration, bool):
        raise ValueError("Concentration must be numeric.")

    try:
        concentration = float(concentration)
    except (TypeError, ValueError):
        raise ValueError("Concentration must be numeric.")

    if concentration < 0:
        raise ValueError("Concentration cannot be negative.")

    for low, high, index_low, index_high in breakpoints:
        if low <= concentration <= high:
            result = (
                (index_high - index_low)
                / (high - low)
            ) * (concentration - low) + index_low

            return round(result, 2)

    return None


def calculate_pm25_sub_index(pm25: float) -> Optional[float]:
    return calculate_sub_index(pm25, PM25_BREAKPOINTS)


def calculate_pm10_sub_index(pm10: float) -> Optional[float]:
    return calculate_sub_index(pm10, PM10_BREAKPOINTS)


def get_aqi_category(index: Optional[float]) -> str:
    """Return the Indian AQI category for an index from 0 to 500."""

    if index is None:
        return "Unavailable"

    if index < 0 or index > 500:
        return "Out of range"

    if index <= 50:
        return "Good"

    if index <= 100:
        return "Satisfactory"

    if index <= 200:
        return "Moderate"

    if index <= 300:
        return "Poor"

    if index <= 400:
        return "Very Poor"

    return "Severe"


def analyze_pollution(
    pm25: float,
    pm10: float,
) -> dict:
    """Calculate particulate sub-indices and a particulate-based index."""

    pm25_index = calculate_pm25_sub_index(pm25)
    pm10_index = calculate_pm10_sub_index(pm10)

    available = [
        value
        for value in [pm25_index, pm10_index]
        if value is not None
    ]

    particulate_index = max(available) if available else None

    return {
        "pm25": float(pm25),
        "pm10": float(pm10),
        "pm25_sub_index": pm25_index,
        "pm10_sub_index": pm10_index,
        "particulate_index": particulate_index,
        "category": get_aqi_category(particulate_index),
        "is_complete_official_aqi": False,
        "note": (
            "Particulate-based estimate only. "
            "Not a complete official AQI."
        ),
    }


def analyze_pollution_dataframe(dataframe):
    """Analyze particulate pollution for every row in a DataFrame."""

    import pandas as pd

    required = ["pm25", "pm10"]

    for column in required:
        if column not in dataframe.columns:
            raise ValueError(f"Missing column: {column}")

    df = dataframe.copy()

    results = df.apply(
        lambda row: analyze_pollution(
            row["pm25"],
            row["pm10"],
        ),
        axis=1,
    )

    result_df = pd.DataFrame(results.tolist(), index=df.index)

    return pd.concat([df, result_df], axis=1)


def pollution_summary(dataframe) -> dict:
    """Calculate summary statistics for particulate concentrations."""

    result = analyze_pollution_dataframe(dataframe)

    return {
        "average_pm25": round(result["pm25"].mean(), 2),
        "average_pm10": round(result["pm10"].mean(), 2),
        "maximum_pm25": round(result["pm25"].max(), 2),
        "maximum_pm10": round(result["pm10"].max(), 2),
        "average_particulate_index": (
            round(result["particulate_index"].dropna().mean(), 2)
            if result["particulate_index"].notna().any()
            else None
        ),
        "category_counts": (
            result["category"].value_counts().to_dict()
        ),
        "is_complete_official_aqi": False,
    }
