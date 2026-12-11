
import streamlit as st
import random
import time


def show_live_monitoring():

    st.title("Live Air Quality Monitoring")

    st.write(
        "Monitor environmental parameters in real time."
    )

    refresh = st.button("Refresh Sensor Readings")

    if "live_reading" not in st.session_state or refresh:

        st.session_state.live_reading = {
            "PM1.0": round(random.uniform(10, 30), 2),
            "PM2.5": round(random.uniform(20, 80), 2),
            "PM10": round(random.uniform(30, 120), 2),
            "Temperature": round(random.uniform(24, 35), 2),
            "Humidity": round(random.uniform(40, 85), 2)
        }

    readings = st.session_state.live_reading

    st.subheader("Current Sensor Measurements")

    col1, col2, col3 = st.columns(3)

    col1.metric("PM1.0", f"{readings['PM1.0']} µg/m³")
    col2.metric("PM2.5", f"{readings['PM2.5']} µg/m³")
    col3.metric("PM10", f"{readings['PM10']} µg/m³")

    col4, col5 = st.columns(2)

    col4.metric(
        "Temperature",
        f"{readings['Temperature']} °C"
    )

    col5.metric(
        "Humidity",
        f"{readings['Humidity']} %"
    )

    st.divider()

    st.subheader("Sensor Information")

    st.write("Device ID: AIR-HUMID-001")
    st.write("Connection: Simulation Mode")
    st.write("Status: Available")

    st.warning(
        "These are simulated readings. "
        "Actual sensor integration will be added later."
    )
