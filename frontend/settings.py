
import streamlit as st


def show_settings():

    st.title("Air Humid Pro Settings")

    st.subheader("Application Preferences")

    application_name = st.text_input(
        "Application Name",
        value="Air Humid Pro"
    )

    refresh_interval = st.selectbox(
        "Dashboard Refresh Interval",
        [5, 10, 15, 30, 60],
        index=2
    )

    temperature_unit = st.selectbox(
        "Temperature Unit",
        ["Celsius", "Fahrenheit"]
    )

    notifications_enabled = st.toggle(
        "Enable Notifications",
        value=True
    )

    st.divider()

    st.subheader("Monitoring Preferences")

    default_location = st.text_input(
        "Default Monitoring Location",
        value="Hooghly, West Bengal"
    )

    st.subheader("Device Preferences")

    device_id = st.text_input(
        "Default Device ID",
        value="AIR-HUMID-001"
    )

    if st.button("Save Settings"):

        st.session_state.app_settings = {

            "application_name": application_name,

            "refresh_interval": refresh_interval,

            "temperature_unit": temperature_unit,

            "notifications_enabled": notifications_enabled,

            "default_location": default_location,

            "device_id": device_id
        }

        st.success("Settings saved successfully!")

    st.divider()

    st.subheader("Application Information")

    st.write("Application: Air Humid Pro")

    st.write("Version: 1.0.0")

    st.write("Platform: Python + Streamlit")

    st.write("Backend: FastAPI")
