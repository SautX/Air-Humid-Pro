
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from analytics.data_processing import SENSOR_COLUMNS


def create_sensor_line_chart(
    dataframe: pd.DataFrame,
    parameter: str = "pm25",
):
    """Create a time-series chart for a sensor parameter."""

    if parameter not in SENSOR_COLUMNS:
        raise ValueError(f"Unsupported parameter: {parameter}")

    if "timestamp" not in dataframe.columns:
        raise ValueError("Timestamp column is required.")

    df = dataframe.copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce",
        utc=True,
    )

    df = df.dropna(subset=["timestamp", parameter])

    return px.line(
        df,
        x="timestamp",
        y=parameter,
        title=f"{parameter.upper()} Monitoring Over Time",
        markers=True,
        labels={
            "timestamp": "Time",
            parameter: f"{parameter.upper()}",
        },
    )


def create_all_sensor_chart(dataframe: pd.DataFrame):
    """Create a multi-parameter time-series chart."""

    if "timestamp" not in dataframe.columns:
        raise ValueError("Timestamp column is required.")

    df = dataframe.copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce",
        utc=True,
    )

    df = df.dropna(subset=["timestamp"])

    melted = df.melt(
        id_vars=["timestamp"],
        value_vars=[
            column
            for column in SENSOR_COLUMNS
            if column in df.columns
        ],
        var_name="parameter",
        value_name="value",
    )

    return px.line(
        melted,
        x="timestamp",
        y="value",
        color="parameter",
        title="Air Humid Pro - Sensor Overview",
        markers=True,
    )


def create_sensor_bar_chart(dataframe: pd.DataFrame):
    """Display average sensor values."""

    available = [
        column
        for column in SENSOR_COLUMNS
        if column in dataframe.columns
    ]

    averages = dataframe[available].mean().reset_index()
    averages.columns = ["parameter", "average"]

    return px.bar(
        averages,
        x="parameter",
        y="average",
        title="Average Sensor Measurements",
        text_auto=".2f",
    )


def create_correlation_heatmap(dataframe: pd.DataFrame):
    """Display correlations between sensor measurements."""

    available = [
        column
        for column in SENSOR_COLUMNS
        if column in dataframe.columns
    ]

    correlation = dataframe[available].corr()

    return px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Sensor Correlation Heatmap",
    )


def create_pollution_gauge(
    value: float,
    parameter: str = "PM2.5",
    maximum: float = 500,
):
    """Create a gauge visualization for a pollutant concentration."""

    if maximum <= 0:
        raise ValueError("Maximum must be positive.")

    if value < 0:
        raise ValueError("Pollution value cannot be negative.")

    return go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            title={"text": f"{parameter} Concentration (µg/m³)"},
            gauge={
                "axis": {"range": [0, maximum]},
                "bar": {"color": "royalblue"},
                "steps": [
                    {"range": [0, maximum * 0.25], "color": "lightgreen"},
                    {"range": [maximum * 0.25, maximum * 0.5], "color": "khaki"},
                    {"range": [maximum * 0.5, maximum * 0.75], "color": "orange"},
                    {"range": [maximum * 0.75, maximum], "color": "lightcoral"},
                ],
            },
        )
    )
