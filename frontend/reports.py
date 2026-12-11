
import streamlit as st
import pandas as pd
from pathlib import Path
from io import BytesIO
from datetime import datetime


def show_reports():

    st.title("Air Quality Reports")

    st.write(
        "Generate and download environmental monitoring reports."
    )

    export_dir = Path("data/exports")
    export_dir.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame({

        "Timestamp": [
            "2026-12-11 10:00:00",
            "2026-12-11 10:05:00",
            "2026-12-11 10:10:00"
        ],

        "Device ID": [
            "AIR-HUMID-001",
            "AIR-HUMID-001",
            "AIR-HUMID-001"
        ],

        "Location": [
            "Hooghly",
            "Hooghly",
            "Hooghly"
        ],

        "PM2.5": [45, 48, 42],

        "PM10": [80, 83, 76],

        "Temperature": [29, 30, 29],

        "Humidity": [65, 64, 66],

        "AQI": [125, 130, 118]
    })

    st.subheader("Monitoring Data")

    st.dataframe(
        df,
        use_container_width=True
    )

    st.divider()

    st.subheader("Download Reports")

    csv_data = df.to_csv(index=False).encode("utf-8")

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="Air Quality Data",
            index=False
        )

    excel_data = excel_buffer.getvalue()

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "Download CSV",
            data=csv_data,
            file_name="air_humid_pro_report.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:

        st.download_button(
            "Download Excel",
            data=excel_data,
            file_name="air_humid_pro_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    if st.button("Save Excel to Exports Folder"):

        filename = (
            "air_humid_pro_"
            + datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".xlsx"
        )

        output_path = export_dir / filename

        output_path.write_bytes(excel_data)

        st.success(
            f"Report saved successfully: {output_path}"
        )
