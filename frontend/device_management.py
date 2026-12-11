
import streamlit as st


def show_device_management():

    st.title("IoT Device Management")

    st.subheader("Bluetooth Device Connection")

    st.write(
        "Connect your Air Humid Pro hardware device."
    )

    device_name = st.text_input(
        "Device Name",
        value="AIR-HUMID-001"
    )

    connection_type = st.selectbox(
        "Bluetooth Type",
        ["Bluetooth Low Energy (BLE)", "Classic Bluetooth"]
    )

    if "device_connected" not in st.session_state:
        st.session_state.device_connected = False

    col1, col2 = st.columns(2)

    with col1:

        if st.button("Connect Device"):

            st.info(
                "Bluetooth connection requires the actual "
                "hardware configuration."
            )

    with col2:

        if st.button("Disconnect Device"):

            st.session_state.device_connected = False
            st.warning("Device disconnected.")

    st.divider()

    st.subheader("Device Details")

    st.write("Device Name:", device_name)
    st.write("Connection Protocol:", connection_type)

    if st.session_state.device_connected:
        st.success("Connected")
    else:
        st.warning("Not connected")

    st.caption(
        "Actual BLE scanning and pairing will be implemented "
        "using the Python Bleak library."
    )
