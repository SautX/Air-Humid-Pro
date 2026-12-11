
import streamlit as st
import pandas as pd
import plotly.express as px


def show_analytics():

    st.title("Air Quality Analytics")

    st.write(
        "Analyze historical environmental measurements."
    )

    df = pd.DataFrame({

        "Time": [
            "10:00",
            "10:05",
            "10:10",
            "10:15",
            "10:20",
            "10:25"
        ],

        "PM2.5": [35, 40, 45, 42, 48, 50],

        "PM10": [65, 70, 80, 76, 85, 90],

        "Temperature": [27, 28, 29, 29, 30, 31],

        "Humidity": [70, 68, 65, 66, 64, 62]
    })

    st.subheader("PM2.5 and PM10 Analysis")

    fig1 = px.line(
        df,
        x="Time",
        y=["PM2.5", "PM10"],
        markers=True
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    st.subheader("Temperature Analysis")

    fig2 = px.bar(
        df,
        x="Time",
        y="Temperature"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    st.subheader("Humidity Analysis")

    fig3 = px.line(
        df,
        x="Time",
        y="Humidity",
        markers=True
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    st.subheader("Statistical Summary")

    st.dataframe(
        df.describe(),
        use_container_width=True
    )

    st.caption(
        "Demonstration dataset. Replace with database readings "
        "for actual historical analysis."
    )
