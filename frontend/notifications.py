
import streamlit as st
from datetime import datetime


def show_notifications():

    st.title("Notifications & Alerts")

    st.write(
        "Monitor important air-quality and device alerts."
    )

    if "alerts" not in st.session_state:

        st.session_state.alerts = [
            {
                "type": "AQI Alert",
                "message": "Moderate air quality detected.",
                "time": datetime.now().strftime("%H:%M:%S")
            },
            {
                "type": "Device Alert",
                "message": "Bluetooth device awaiting connection.",
                "time": datetime.now().strftime("%H:%M:%S")
            }
        ]

    st.subheader("Recent Notifications")

    for alert in reversed(st.session_state.alerts):

        with st.container(border=True):

            st.write("**" + alert["type"] + "**")

            st.write(alert["message"])

            st.caption("Time: " + alert["time"])

    st.divider()

    if st.button("Clear Notifications"):

        st.session_state.alerts = []

        st.success("Notifications cleared.")

    if st.button("Generate Test AQI Alert"):

        st.session_state.alerts.append({
            "type": "Test AQI Alert",
            "message": "A new test pollution alert was generated.",
            "time": datetime.now().strftime("%H:%M:%S")
        })

        st.rerun()
