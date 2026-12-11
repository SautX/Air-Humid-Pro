
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime


def show_dashboard():

    st.title("Air Humid Pro")
    st.subheader("Air Quality Monitoring Dashboard")

    st.caption(
        f"Last updated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
    )

    st.divider()

    # Sample monitoring values
    aqi = 125
    pm25 = 45
    pm10 = 80
    temperature = 29
    humidity = 65

    st.subheader("Environmental Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Air Quality Index", aqi, "+5")
    col2.metric("PM2.5", f"{pm25} µg/m³")
    col3.metric("PM10", f"{pm10} µg/m³")

    col4, col5, col6 = st.columns(3)

    col4.metric("Temperature", f"{temperature} °C")
    col5.metric("Humidity", f"{humidity} %")
    col6.metric("Device Status", "Online")

    st.divider()

    st.subheader("Air Quality Trends")

    df = pd.DataFrame({
        "Time": ["10:00", "10:05", "10:10", "10:15", "10:20"],
        "PM2.5": [35, 40, 45, 42, 48],
        "PM10": [65, 70, 80, 76, 85]
    })

    fig = px.line(
        df,
        x="Time",
        y=["PM2.5", "PM10"],
        markers=True,
        title="Particulate Matter Monitoring"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Monitoring Status")

    st.info("Monitoring dashboard is running.")

    st.caption(
        "Demo readings are illustrative, not live sensor measurements."
    )
