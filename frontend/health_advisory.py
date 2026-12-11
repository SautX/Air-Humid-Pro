
import streamlit as st


def get_health_advice(aqi):

    if aqi <= 50:

        return (
            "Good",
            "Air quality is satisfactory. "
            "Normal outdoor activities are suitable."
        )

    elif aqi <= 100:

        return (
            "Satisfactory",
            "Generally acceptable air quality. "
            "Sensitive individuals should monitor symptoms."
        )

    elif aqi <= 200:

        return (
            "Moderate",
            "Sensitive individuals should reduce prolonged "
            "outdoor exposure."
        )

    elif aqi <= 300:

        return (
            "Poor",
            "Reduce prolonged outdoor exposure and avoid "
            "strenuous outdoor activity."
        )

    elif aqi <= 400:

        return (
            "Very Poor",
            "Avoid prolonged outdoor exposure. "
            "Follow public-health advisories."
        )

    else:

        return (
            "Severe",
            "Minimize outdoor exposure and follow "
            "official health guidance."
        )


def show_health_advisory():

    st.title("Health Advisory System")

    st.write(
        "Health recommendations based on air-quality levels."
    )

    aqi = st.number_input(
        "Enter AQI Value",
        min_value=0,
        max_value=500,
        value=125
    )

    if st.button("Generate Health Recommendation"):

        category, advice = get_health_advice(aqi)

        st.subheader("Air Quality Category")

        st.metric("AQI Category", category)

        st.subheader("Health Recommendation")

        st.info(advice)

    st.divider()

    st.subheader("AQI Reference Categories")

    st.write("0–50: Good")
    st.write("51–100: Satisfactory")
    st.write("101–200: Moderate")
    st.write("201–300: Poor")
    st.write("301–400: Very Poor")
    st.write("401–500: Severe")

    st.caption(
        "General recommendations, not individual medical advice."
    )
