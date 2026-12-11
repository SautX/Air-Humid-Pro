
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium


def show_aqi_map():

    st.title("Air Quality Location Map")

    st.write(
        "Explore geographical air-quality monitoring locations."
    )

    locations = pd.DataFrame({
        "Location": ["Hooghly", "Kolkata", "Burdwan"],
        "Latitude": [22.90, 22.57, 23.23],
        "Longitude": [88.39, 88.36, 87.86],
        "AQI": [125, 145, 95]
    })

    selected = st.selectbox(
        "Select Location",
        locations["Location"]
    )

    selected_data = locations[
        locations["Location"] == selected
    ].iloc[0]

    st.metric(
        "Selected Location AQI",
        int(selected_data["AQI"])
    )

    m = folium.Map(
        location=[
            selected_data["Latitude"],
            selected_data["Longitude"]
        ],
        zoom_start=9
    )

    for _, row in locations.iterrows():

        folium.Marker(
            location=[
                row["Latitude"],
                row["Longitude"]
            ],
            popup=(
                f"{row['Location']} - AQI: {row['AQI']}"
            ),
            tooltip=row["Location"]
        ).add_to(m)

    st_folium(
        m,
        width=None,
        height=500
    )

    st.caption(
        "Location values and AQI readings are demonstration data."
    )
