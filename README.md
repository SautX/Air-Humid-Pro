# Air Humid Pro

### Smart Air Quality and Humidity Monitoring System

Air Humid Pro is a Python-based IoT air quality and humidity monitoring platform designed to monitor environmental conditions, analyze particulate pollution, visualize sensor readings, and provide pollution-related insights.

The system is designed to integrate physical IoT sensors through Bluetooth Low Energy (BLE), process environmental data, store measurements in a database, and display monitoring information through an interactive dashboard.

---

## 1. Project Overview

Air Humid Pro provides a centralized platform for:

- Air quality monitoring.
- PM1.0, PM2.5 and PM10 monitoring.
- Temperature monitoring.
- Relative humidity monitoring.
- Bluetooth Low Energy device integration.
- Real-time sensor data visualization.
- Pollution analysis.
- Basic pollution forecasting.
- Location-based pollution mapping.
- Health advisory information.
- Automated CSV, Excel and PDF reports.
- Sensor data storage and historical analysis.

---

## 2. Main Features

### IoT and Hardware Integration

- Bluetooth Low Energy communication.
- Device scanning and connection.
- Sensor data acquisition architecture.
- Device configuration.
- Sensor data simulator.

### Environmental Monitoring

- PM1.0 monitoring.
- PM2.5 monitoring.
- PM10 monitoring.
- Temperature monitoring.
- Humidity monitoring.

### Analytics and Machine Learning

- Data cleaning and preprocessing.
- Statistical analysis.
- Interactive visualizations.
- Pollution sub-index calculations.
- Linear regression-based forecasting.
- Historical data analysis.

### Maps and Location

- Google Maps Geocoding integration.
- Location tracking.
- Distance calculation.
- Interactive pollution maps.
- Device location visualization.

### Reports

- CSV report generation.
- Excel report generation.
- PDF report generation.
- Sensor measurement summaries.

### Backend and Database

- FastAPI REST API.
- SQLAlchemy ORM.
- SQLite database.
- Sensor reading management.
- Device management.
- Location management.

### Frontend

- Streamlit dashboard.
- Live monitoring interface.
- Device management interface.
- Analytics dashboard.
- Pollution maps.
- Reports interface.

---

## 3. Technology Stack

| Category             | Technologies            |
| -------------------- | ----------------------- |
| Programming Language | Python                  |
| Frontend             | Streamlit               |
| Backend              | FastAPI                 |
| Database             | SQLite, SQLAlchemy      |
| Data Processing      | Pandas, NumPy           |
| Visualization        | Plotly, Matplotlib      |
| Machine Learning     | Scikit-learn            |
| Bluetooth            | Bleak                   |
| Maps                 | Google Maps API, Folium |
| Excel                | OpenPyXL, XlsxWriter    |
| PDF                  | ReportLab               |
| Testing              | Pytest                  |
| API Communication    | HTTPX, Requests         |

---

## 4. Project Architecture

```text
Air Humid Pro
      |
      v
IoT Hardware / Sensor Simulator
      |
      v
Bluetooth Low Energy
      |
      v
Sensor Data Processing
      |
      v
FastAPI Backend
      |
      v
SQLAlchemy Database
      |
      v
Analytics and Machine Learning
      |
      v
Streamlit Dashboard
      |
      +------> Pollution Maps
      |
      +------> Health Advisory
      |
      +------> CSV Reports
      |
      +------> Excel Reports
      |
      +------> PDF Reports
```

---

## 5. Project Structure

```text
Air Humid Pro/
│
├── analytics/
│   ├── __init__.py
│   ├── data_processing.py
│   ├── data_visualization.py
│   ├── pollution_analysis.py
│   └── pollution_forecasting.py
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── routes/
│   ├── services/
│   └── database/
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── data/
│   ├── sample/
│   ├── exports/
│   └── .gitkeep
│
├── frontend/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── live_monitoring.py
│   ├── device_management.py
│   ├── aqi_map.py
│   ├── health_advisory.py
│   ├── analytics.py
│   ├── reports.py
│   ├── notifications.py
│   └── settings.py
│
├── iot/
│   ├── __init__.py
│   ├── bluetooth/
│   ├── sensors/
│   ├── device/
│   └── simulator.py
│
├── maps/
│   ├── __init__.py
│   ├── google_maps.py
│   ├── location_tracker.py
│   └── pollution_map.py
│
├── reports/
│   ├── __init__.py
│   ├── excel_report.py
│   ├── csv_report.py
│   └── pdf_report.py
│
├── tests/
│   ├── __init__.py
│   ├── test_sensor.py
│   ├── test_aqi.py
│   ├── test_bluetooth.py
│   ├── test_database.py
│   └── test_reports.py
│
├── utils/
│   ├── __init__.py
│   ├── validators.py
│   └── helpers.py
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── LICENSE
```

---

## 6. Installation

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Enter the project directory

```bash
cd "Air Humid Pro"
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

---

## 7. Environment Configuration

Create a `.env` file in the project root.

Copy the contents from `.env.example`.

Configure your API keys:

```env
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
OPENWEATHERMAP_API_KEY=your_weather_api_key
AQICN_API_KEY=your_aqi_api_key
```

Never upload your real `.env` file to GitHub.

---

## 8. Run the IoT Simulator

```bash
python -m iot.simulator
```

The simulator generates illustrative environmental sensor readings without requiring physical hardware.

---

## 9. Run the FastAPI Backend

```bash
python -m uvicorn backend.main:app --reload --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

---

## 10. Run the Streamlit Dashboard

```bash
python -m streamlit run app.py
```

The dashboard will normally be available at:

http://localhost:8501

---

## 11. Generate Reports

The reporting module supports:

- CSV exports.
- Excel workbooks.
- PDF reports.

Generated files are stored in:

```text
data/exports/
```

---

## 12. Run Automated Tests

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

---

## 13. Configuration and Hardware Requirements

Actual hardware integration requires:

- A compatible BLE-enabled microcontroller or device.
- Compatible particulate matter sensor.
- Temperature sensor.
- Humidity sensor.
- Actual Bluetooth service and characteristic UUIDs.
- The device's sensor-data transmission protocol.

The current simulator can be used before the physical hardware is connected.

---

## 14. Important Notes

- Simulator-generated readings are not actual environmental measurements.
- The particulate-based index is not a complete official AQI.
- Forecasting is a baseline trend estimate and requires validation before operational use.
- Actual Bluetooth integration depends on the selected hardware and data protocol.
- Google Maps API usage may require billing and API restrictions.

---

## 15. Future Enhancements

- ESP32 hardware integration.
- Live BLE sensor acquisition.
- PostgreSQL database support.
- Advanced air quality forecasting.
- Machine learning anomaly detection.
- Interactive pollution heatmaps.
- User authentication and role-based access.
- Cloud deployment.
- Docker-based deployment.
- Mobile-friendly monitoring interface.

---

## 16. License

This project is distributed under the MIT License. See the LICENSE file for details.

---

## 17. Acknowledgement

Air Humid Pro is an educational and engineering project focused on IoT-based environmental monitoring, data analytics, and intelligent pollution visualization.
