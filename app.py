# =============================================================================
# AIR HUMID PRO - FULL STREAMLIT APPLICATION
# Version: 1.2.0
# Self-contained root app.py; optional project modules are not required.
# Demo readings are simulated. PM2.5 AQI is an estimate, not official AQI.
# =============================================================================

# 1. IMPORTS
import io
import os
import math
import uuid
import random
import logging
from pathlib import Path
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import streamlit as st

try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY = True
except ImportError:
    px = go = None
    PLOTLY = False

try:
    import folium
    from streamlit_folium import st_folium
    FOLIUM = True
except ImportError:
    folium = st_folium = None
    FOLIUM = False

try:
    from sklearn.linear_model import LinearRegression
    SKLEARN = True
except ImportError:
    LinearRegression = None
    SKLEARN = False

try:
    import openpyxl
    OPENPYXL = True
except ImportError:
    openpyxl = None
    OPENPYXL = False

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    REPORTLAB = True
except ImportError:
    REPORTLAB = False

try:
    import requests
    REQUESTS = True
except ImportError:
    requests = None
    REQUESTS = False

# 2. CONFIGURATION
APP_NAME = "Air Humid Pro"
APP_VERSION = "1.2.0"
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"
LOG_DIR = BASE_DIR / "logs"
for folder in (DATA_DIR, EXPORT_DIR, LOG_DIR):
    folder.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(LOG_DIR / "air_humid_pro.log"),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(APP_NAME)

# 3. STREAMLIT CONFIGURATION
st.set_page_config(
    page_title=APP_NAME,
    page_icon="🌫️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 4. GRAPHICAL THEME
st.markdown(r"""
<style>
:root{--ahp-bg:#07111f;--ahp-panel:#102238;--ahp-panel-2:#142b43;--ahp-line:#25445f;--ahp-cyan:#45dcff;--ahp-blue:#258bff;--ahp-text:#eef8ff;--ahp-muted:#9db4c9}
.stApp{background:radial-gradient(ellipse at 12% 0%,rgba(31,177,230,.16),transparent 34%),radial-gradient(ellipse at 92% 14%,rgba(48,113,255,.12),transparent 30%),linear-gradient(145deg,#050d18 0%,#09182a 48%,#07111f 100%);color:var(--ahp-text)}
.block-container{max-width:1660px;padding-top:1.25rem;padding-bottom:3rem}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#091827 0%,#071321 100%);border-right:1px solid rgba(69,220,255,.18)}
section[data-testid="stSidebar"]>div{padding-top:1.2rem}
h1,h2,h3,h4{color:var(--ahp-text)!important;letter-spacing:.01em}
p,label,span{color:#d5e6f5}
small,.stCaption{color:var(--ahp-muted)!important}
div[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(20,48,73,.96),rgba(10,29,48,.96));border:1px solid rgba(69,220,255,.22);border-radius:17px;padding:17px;box-shadow:0 8px 28px rgba(0,0,0,.18),inset 0 1px 0 rgba(255,255,255,.035);transition:transform .2s ease,border-color .2s ease}
div[data-testid="stMetric"]:hover{transform:translateY(-2px);border-color:rgba(69,220,255,.55)}
div[data-testid="stMetric"] label{color:var(--ahp-muted)!important}
div[data-testid="stMetric"] [data-testid="stMetricValue"]{color:#f4fbff!important;font-weight:850}
.stButton>button,.stDownloadButton>button{border-radius:11px;border:1px solid rgba(69,220,255,.55);background:linear-gradient(120deg,#087da7,#155caa);color:white;font-weight:750;box-shadow:0 0 16px rgba(35,181,235,.14);transition:all .2s ease}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#8af0ff;box-shadow:0 0 22px rgba(69,220,255,.32);transform:translateY(-1px);color:white}
.stTabs [data-baseweb="tab"]{background:rgba(16,32,53,.86);border-radius:9px 9px 0 0}
.stTabs [aria-selected="true"]{background:#173b5c!important;color:var(--ahp-cyan)!important}
div[data-testid="stDataFrame"]{border:1px solid var(--ahp-line);border-radius:13px;overflow:hidden}
.ahp-header{display:flex;justify-content:space-between;align-items:center;gap:18px;padding:23px 25px;background:linear-gradient(115deg,rgba(19,48,75,.96),rgba(10,30,51,.96));border:1px solid rgba(69,220,255,.24);border-radius:20px;margin-bottom:21px;box-shadow:0 12px 34px rgba(0,0,0,.2),0 0 26px rgba(37,139,255,.08);position:relative;overflow:hidden}
.ahp-header:after{content:"";position:absolute;inset:auto -10% -85% 45%;height:170%;background:radial-gradient(ellipse,rgba(69,220,255,.13),transparent 62%);pointer-events:none}
.ahp-title{color:#f3fbff;font-size:1.72rem;font-weight:900;letter-spacing:.01em}.ahp-subtitle{color:#a9c1d6;font-size:.91rem;margin-top:5px}
.ahp-footer{text-align:center;color:#7892aa;font-size:.78rem;padding:24px 0;border-top:1px solid rgba(69,220,255,.16);margin-top:38px}
.ahp-brand{display:flex;align-items:center;gap:12px;padding:10px 7px 18px;border-bottom:1px solid rgba(69,220,255,.2);margin-bottom:15px}
.ahp-brand-name{font-size:1.17rem;font-weight:900;letter-spacing:.075em;color:#eafaff;text-shadow:0 0 10px rgba(69,220,255,.5),0 0 24px rgba(37,139,255,.24);line-height:1.1}
.ahp-brand-tag{font-size:.68rem;color:#91adc4;margin-top:5px;letter-spacing:.06em}
.ahp-logo-wrap{width:58px;height:58px;flex:0 0 58px;border-radius:18px;display:grid;place-items:center;background:radial-gradient(circle at 50% 42%,rgba(69,220,255,.25),rgba(19,87,133,.18) 55%,rgba(7,20,36,.95));border:1px solid rgba(94,231,255,.65);box-shadow:0 0 10px rgba(69,220,255,.55),0 0 28px rgba(37,139,255,.34),inset 0 0 18px rgba(69,220,255,.18);animation:ahpGlow 3.2s ease-in-out infinite}
.ahp-logo-wrap svg{width:43px;height:43px;filter:drop-shadow(0 0 7px rgba(69,220,255,.8))}
.ahp-live-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#42efbd;box-shadow:0 0 10px #42efbd;margin-right:7px}
@keyframes ahpGlow{0%,100%{box-shadow:0 0 9px rgba(69,220,255,.42),0 0 23px rgba(37,139,255,.22),inset 0 0 15px rgba(69,220,255,.12)}50%{box-shadow:0 0 16px rgba(69,220,255,.78),0 0 38px rgba(37,139,255,.42),inset 0 0 22px rgba(69,220,255,.25)}}
hr{border-color:rgba(69,220,255,.17)}
@media(max-width:700px){.ahp-header{padding:17px;align-items:flex-start}.ahp-title{font-size:1.35rem}.ahp-brand-name{font-size:1rem}}
</style>
""", unsafe_allow_html=True)

# 5. BASIC HELPERS
def now():
    return datetime.now()

def make_id(prefix="AHP"):
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"

def num(value, default=0.0):
    try:
        result = float(value)
        return result if math.isfinite(result) else default
    except (TypeError, ValueError):
        return default

def integer(value, default=0):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default

def clamp(value, low, high):
    return max(low, min(high, value))

def time_text(value):
    try:
        return pd.Timestamp(value).strftime("%d %b %Y, %I:%M:%S %p")
    except Exception:
        return str(value)

def activity(message, category="INFO"):
    st.session_state.activity.insert(0, {
        "time": now(), "category": category, "message": str(message)
    })
    st.session_state.activity = st.session_state.activity[:250]
    logger.info("%s: %s", category, message)

def notify(title, message, level="info"):
    st.session_state.notifications.insert(0, {
        "id": make_id("NOT"), "time": now(), "title": title,
        "message": message, "level": level, "read": False
    })
    st.session_state.notifications = st.session_state.notifications[:150]
    activity(f"Notification: {title}", "NOTIFICATION")


# Backwards-compatible aliases used by the extended pages.
number = num
timestamp_text = time_text


def temperature_category(temperature):
    """Classify indoor temperature for a simple comfort summary."""
    value = number(temperature)
    if value < 18:
        return "Cold"
    if value <= 26:
        return "Comfortable"
    if value <= 30:
        return "Warm"
    return "Hot"

# 6. AIR QUALITY CLASSIFICATION
def estimate_pm25_aqi(pm25):
    """Simplified PM2.5 AQI sub-index; not an official multi-pollutant AQI."""
    value = max(0.0, num(pm25))
    ranges = [
        (0.0, 12.0, 0, 50), (12.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150), (55.5, 150.4, 151, 200),
        (150.5, 250.4, 201, 300), (250.5, 350.4, 301, 400),
        (350.5, 500.4, 401, 500),
    ]
    for clo, chi, ilo, ihi in ranges:
        if clo <= value <= chi:
            return int(round((ihi-ilo)/(chi-clo)*(value-clo)+ilo))
    return 500

def aqi_category(aqi):
    value = integer(aqi)
    if value <= 50: return "Good", "green", "Air quality is in the lowest displayed category."
    if value <= 100: return "Moderate", "yellow", "Some unusually sensitive people may reduce prolonged exertion."
    if value <= 150: return "Unhealthy for Sensitive Groups", "orange", "Sensitive groups may reduce prolonged outdoor exertion."
    if value <= 200: return "Unhealthy", "red", "Consider reducing prolonged outdoor exertion."
    if value <= 300: return "Very Unhealthy", "purple", "Avoid strenuous outdoor activity where practical."
    return "Hazardous", "maroon", "Follow official local public-health guidance."

def humidity_category(humidity):
    value = num(humidity)
    if value < 30: return "Low", "The air may feel dry."
    if value <= 60: return "Comfortable", "Within a commonly used indoor comfort range."
    if value <= 70: return "Elevated", "Consider ventilation and check for condensation."
    return "High", "Persistent high humidity can contribute to dampness and mould."

# 7. DEVICES AND SIMULATED SENSOR DATA
def default_devices():
    t = now()
    return [
        {"device_id":"AHP-SENSOR-001","name":"Main Indoor Sensor","type":"Indoor Air Monitor","location":"Living Room","status":"ONLINE","connection":"SIMULATOR","battery":96,"firmware":APP_VERSION,"last_seen":t,"latitude":22.5726,"longitude":88.3639},
        {"device_id":"AHP-SENSOR-002","name":"Outdoor Sensor","type":"Outdoor Air Monitor","location":"Terrace","status":"ONLINE","connection":"SIMULATOR","battery":82,"firmware":APP_VERSION,"last_seen":t,"latitude":22.5750,"longitude":88.3680},
        {"device_id":"AHP-SENSOR-003","name":"Office Sensor","type":"Indoor Air Monitor","location":"Office","status":"WARNING","connection":"SIMULATOR","battery":24,"firmware":APP_VERSION,"last_seen":t-timedelta(minutes=8),"latitude":22.5700,"longitude":88.3600},
    ]

def generate_reading(device):
    hour = now().hour
    base_temp = 26 if hour < 7 else 32 if 11 <= hour <= 16 else 29
    pm25 = random.uniform(7, 95)
    reading = {
        "reading_id": make_id("READ"), "device_id": device["device_id"],
        "device_name": device["name"], "location": device["location"],
        "timestamp": now(), "temperature": round(base_temp+random.uniform(-2.2,2.2),2),
        "humidity": round(random.uniform(42,82),2), "pm25": round(pm25,2),
        "pm10": round(pm25*random.uniform(1.25,1.9),2),
        "co2": round(random.uniform(420,1200),1),
        "pressure": round(random.uniform(995,1018),1),
        "latitude": num(device["latitude"]), "longitude": num(device["longitude"]),
        "source": "SIMULATED",
    }
    reading["aqi"] = estimate_pm25_aqi(reading["pm25"])
    return reading

def sample_history(records=168):
    rows = []
    start = now()-timedelta(hours=records-1)
    for i in range(records):
        stamp = start+timedelta(hours=i)
        temp = 28+3.5*math.sin(i/24*math.pi)+random.uniform(-1.3,1.3)
        humidity = 62+11*math.sin(i/18)+random.uniform(-4,4)
        pm25 = max(1,28+13*math.sin(i/11)+random.uniform(-7,9))
        row = {
            "reading_id":make_id("READ"),"device_id":"AHP-SENSOR-001",
            "device_name":"Main Indoor Sensor","location":"Living Room",
            "timestamp":stamp,"temperature":round(clamp(temp,18,42),2),
            "humidity":round(clamp(humidity,25,95),2),"pm25":round(pm25,2),
            "pm10":round(pm25*random.uniform(1.25,1.8),2),
            "co2":round(random.uniform(420,1100),1),
            "pressure":round(random.uniform(995,1018),1),
            "latitude":22.5726,"longitude":88.3639,"source":"SIMULATED"
        }
        row["aqi"] = estimate_pm25_aqi(row["pm25"])
        rows.append(row)
    return pd.DataFrame(rows)

# 8. SESSION STATE - IMPORTANT STARTUP FIX
def initialize_state():
    """Called by main only after every function above has been defined."""
    defaults = {
        "selected_page":"Overview", "city":"Kolkata", "country":"India",
        "latitude":22.5726,"longitude":88.3639,"devices":None,"history":None,
        "notifications":[],"activity":[],"auto_refresh":False,"refresh_seconds":10,
        "backend_url":os.getenv("AIRHUMID_API_URL", ""),"data_source":"Simulator",
        "humidity_warning":70.0,"pm25_warning":35.0,"pm10_warning":50.0,
        "aqi_warning":100,"report_title":"Air Humid Pro Report",
        "temperature_unit":"Celsius","map_zoom":11,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if st.session_state.devices is None:
        st.session_state.devices = default_devices()
    if st.session_state.history is None:
        st.session_state.history = sample_history()
    if not st.session_state.activity:
        st.session_state.activity.append({"time":now(),"category":"SYSTEM","message":"Application initialized"})

def history_df():
    value = st.session_state.history
    return value.copy() if isinstance(value,pd.DataFrame) else pd.DataFrame(value)

def latest_reading():
    df = history_df()
    if df.empty: return None
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"],errors="coerce")
        df = df.sort_values("timestamp")
    return df.iloc[-1].to_dict()

def save_reading(reading):
    required = ["temperature","humidity","pm25","pm10"]
    for field in required:
        if field not in reading: return False, f"Missing field: {field}"
    if not 0 <= num(reading["humidity"],-1) <= 100: return False,"Humidity must be between 0 and 100."
    if not -50 <= num(reading["temperature"],-999) <= 100: return False,"Invalid temperature."
    if num(reading["pm25"],-1) < 0 or num(reading["pm10"],-1) < 0: return False,"Particulate values cannot be negative."
    df = pd.concat([history_df(),pd.DataFrame([reading])],ignore_index=True)
    st.session_state.history = df.tail(10000).reset_index(drop=True)
    return True,"Reading saved."

# 9. UI COMPONENTS
def logo_markup(size=58):
    """Inline vector logo: atmospheric airflow, droplet and sensor core."""
    return f'''<div class="ahp-logo-wrap" style="width:{size}px;height:{size}px;flex-basis:{size}px">
    <svg viewBox="0 0 100 100" role="img" aria-label="Air Humid Pro logo" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="ahpDrop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d9fbff"/><stop offset=".48" stop-color="#45dcff"/><stop offset="1" stop-color="#258bff"/></linearGradient>
        <linearGradient id="ahpWave" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#258bff"/><stop offset=".55" stop-color="#45dcff"/><stop offset="1" stop-color="#a8f7ff"/></linearGradient>
      </defs>
      <path d="M50 10 C40 27 27 40 27 57 C27 72 37 84 50 84 C64 84 74 72 74 57 C74 40 60 25 50 10Z" fill="url(#ahpDrop)" opacity=".95"/>
      <path d="M39 58 C42 49 47 43 53 37" fill="none" stroke="#f2feff" stroke-width="5" stroke-linecap="round" opacity=".8"/>
      <path d="M15 43 C25 35 33 35 41 39 M59 39 C69 35 77 35 86 43" fill="none" stroke="url(#ahpWave)" stroke-width="4" stroke-linecap="round"/>
      <path d="M11 55 C22 49 29 49 37 53 M63 53 C72 49 79 49 89 55" fill="none" stroke="url(#ahpWave)" stroke-width="3" stroke-linecap="round" opacity=".85"/>
      <circle cx="50" cy="65" r="5" fill="#efffff" opacity=".95"/>
    </svg></div>'''

def header(title,subtitle,icon="🌫️"):
    st.markdown(
        f'''<div class="ahp-header"><div style="display:flex;align-items:center;gap:17px;position:relative;z-index:1">
        {logo_markup(64)}<div><div class="ahp-title">{icon} {title}</div>
        <div class="ahp-subtitle">{subtitle}</div></div></div>
        <div style="font-size:2.35rem;filter:drop-shadow(0 0 12px rgba(69,220,255,.55));position:relative;z-index:1">{icon}</div></div>''',
        unsafe_allow_html=True,
    )

def section(title,caption=None):
    st.subheader(title)
    if caption: st.caption(caption)

def metric_row(reading):
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Temperature",f"{num(reading.get('temperature')):.1f} °C")
    c2.metric("Humidity",f"{num(reading.get('humidity')):.1f}%")
    c3.metric("PM2.5",f"{num(reading.get('pm25')):.1f} µg/m³")
    c4.metric("Estimated AQI",integer(reading.get("aqi")))

def line_chart(df,metric,title):
    if df.empty or metric not in df.columns or "timestamp" not in df.columns:
        st.info(f"No {metric} chart data available."); return
    work=df.copy(); work["timestamp"]=pd.to_datetime(work["timestamp"],errors="coerce"); work=work.dropna(subset=["timestamp"]).sort_values("timestamp")
    if work.empty: st.info("No valid timestamps."); return
    if PLOTLY:
        fig=px.line(work,x="timestamp",y=metric,markers=True,title=title)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#d7e3f0")
        fig.update_xaxes(gridcolor="#243a54"); fig.update_yaxes(gridcolor="#243a54")
        st.plotly_chart(fig,use_container_width=True)
    else: st.line_chart(work.set_index("timestamp")[[metric]],use_container_width=True)

def multi_chart(df,metrics):
    available=[m for m in metrics if m in df.columns]
    if not available: st.info("No selected metrics available."); return
    if PLOTLY and "timestamp" in df.columns:
        fig=go.Figure()
        for metric in available: fig.add_trace(go.Scatter(x=df["timestamp"],y=df[metric],mode="lines",name=metric.upper()))
        fig.update_layout(title="Environmental Measurements",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#d7e3f0")
        st.plotly_chart(fig,use_container_width=True)
    else: st.line_chart(df.set_index("timestamp")[available],use_container_width=True)

def gauge(value,title,maximum=100,suffix=""):
    v=clamp(num(value),0,maximum)
    if PLOTLY:
        fig=go.Figure(go.Indicator(mode="gauge+number",value=v,number={"suffix":suffix,"font":{"color":"#f3f7fc"}},title={"text":title,"font":{"color":"#9aaec4"}},gauge={"axis":{"range":[0,maximum]},"bar":{"color":"#35c6f4"},"bgcolor":"#102035","bordercolor":"#243a54"}))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",font_color="#f3f7fc",height=250,margin=dict(l=20,r=20,t=50,b=10))
        st.plotly_chart(fig,use_container_width=True)
    else:
        st.metric(title,f"{v:.1f}{suffix}"); st.progress(v/maximum if maximum else 0)

def readings_table(df,limit=20):
    if df.empty: st.info("No readings available."); return
    cols=[c for c in ["timestamp","device_name","location","temperature","humidity","pm25","pm10","aqi","source"] if c in df.columns]
    st.dataframe(df[cols].sort_values("timestamp",ascending=False).head(limit),use_container_width=True,hide_index=True)

# 10. ALERT MANAGEMENT
def evaluate_alerts(reading):
    checks=[
        (num(reading.get("humidity"))>st.session_state.humidity_warning,"High humidity",f"Humidity is {num(reading.get('humidity')):.1f}%"),
        (num(reading.get("pm25"))>st.session_state.pm25_warning,"PM2.5 threshold exceeded",f"PM2.5 is {num(reading.get('pm25')):.1f} µg/m³"),
        (num(reading.get("pm10"))>st.session_state.pm10_warning,"PM10 threshold exceeded",f"PM10 is {num(reading.get('pm10')):.1f} µg/m³"),
        (integer(reading.get("aqi"))>st.session_state.aqi_warning,"Elevated estimated AQI",f"Estimated PM2.5 AQI is {integer(reading.get('aqi'))}"),
    ]
    for condition,title,message in checks:
        if condition: notify(title,message,"warning")

# 11. OVERVIEW DASHBOARD
def page_overview():
    header("Air Quality Overview","Monitor air quality, humidity, devices and trends.","🌫️")
    df=history_df(); reading=latest_reading()
    if reading is None: st.warning("No sensor readings available."); return
    st.caption(f"Latest reading: {time_text(reading.get('timestamp'))} | Source: {reading.get('source','Unknown')}")
    metric_row(reading); st.divider()
    left,right=st.columns(2)
    with left:
        gauge(reading.get("aqi",0),"Estimated PM2.5 AQI",500)
        category,_,advice=aqi_category(reading.get("aqi",0)); st.markdown(f"**AQI category:** {category}"); st.write(advice)
    with right:
        gauge(reading.get("humidity",0),"Relative Humidity",100,"%")
        hcat,hadvice=humidity_category(reading.get("humidity",0)); st.markdown(f"**Humidity condition:** {hcat}"); st.write(hadvice)
    st.divider(); section("Environmental Trends")
    a,b=st.columns(2)
    with a: line_chart(df,"pm25","PM2.5 History")
    with b: line_chart(df,"humidity","Humidity History")
    st.divider(); section("Device Status")
    devices=st.session_state.devices
    online=sum(d["status"]=="ONLINE" for d in devices); warning=sum(d["status"]=="WARNING" for d in devices); offline=sum(d["status"]=="OFFLINE" for d in devices)
    a,b,c,d=st.columns(4); a.metric("Registered Devices",len(devices)); b.metric("Online",online); c.metric("Warning",warning); d.metric("Offline",offline)
    st.divider(); section("Recent Sensor Readings"); readings_table(df,10)
    st.divider(); section("Recent Notifications")
    unread=[n for n in st.session_state.notifications if not n["read"]]
    if not unread: st.success("No unread notifications.")
    for item in unread[:5]:
        if item["level"]=="warning": st.warning(f"**{item['title']}** — {item['message']}")
        else: st.info(f"**{item['title']}** — {item['message']}")

# 12. LIVE MONITORING
def page_live():
    header("Live Monitoring","Generate and inspect sensor readings in this session.","📡")
    st.info("Simulator mode is active. These values are software-generated, not physical sensor measurements.")
    a,b,c=st.columns(3)
    with a:
        if st.button("Generate New Reading",use_container_width=True):
            device=next((d for d in st.session_state.devices if d["status"]=="ONLINE"),None)
            if device:
                reading=generate_reading(device); ok,msg=save_reading(reading)
                if ok: evaluate_alerts(reading); activity(f"Simulated reading from {device['name']}","SENSOR"); st.success("New simulated reading generated."); st.rerun()
                else: st.error(msg)
            else: st.warning("No online devices.")
    with b:
        if st.button("Generate 10 Readings",use_container_width=True):
            online=[d for d in st.session_state.devices if d["status"]=="ONLINE"]
            if not online: st.warning("No online devices.")
            else:
                for _ in range(10): save_reading(generate_reading(random.choice(online)))
                st.success("Generated 10 simulated readings."); st.rerun()
    with c:
        if st.button("Refresh Display",use_container_width=True): st.rerun()
    reading=latest_reading(); st.divider()
    if reading: metric_row(reading); st.caption(f"{reading.get('device_name')} · {reading.get('location')} · {time_text(reading.get('timestamp'))}")
    df=history_df(); a,b=st.columns(2)
    with a: line_chart(df,"temperature","Temperature")
    with b: line_chart(df,"pm25","PM2.5")
    section("Recent Reading History"); readings_table(df,30)

# 13. DEVICE MANAGEMENT
def register_device(name,kind,location,lat,lon):
    if not name.strip() or not location.strip(): return False,"Device name and location are required."
    if not -90<=num(lat,999)<=90 or not -180<=num(lon,999)<=180: return False,"Invalid coordinates."
    device={"device_id":make_id(),"name":name.strip(),"type":kind,"location":location.strip(),"status":"ONLINE","connection":"SIMULATOR","battery":100,"firmware":APP_VERSION,"last_seen":now(),"latitude":num(lat),"longitude":num(lon)}
    st.session_state.devices.append(device); activity(f"Device registered: {name}","DEVICE"); notify("Device registered",f"{name} was added.","success")
    return True,device["device_id"]

def page_devices():
    header("Device Management","Register and manage sensor device records.","🔌")
    st.warning("These are session-based demo records. This page does not pair physical Bluetooth hardware.")
    t1,t2,t3=st.tabs(["Registered Devices","Add Device","BLE Information"])
    with t1:
        st.dataframe(pd.DataFrame(st.session_state.devices),use_container_width=True,hide_index=True)
        if st.session_state.devices:
            options={f"{d['name']} ({d['device_id']})":d['device_id'] for d in st.session_state.devices}
            label=st.selectbox("Select device",list(options)); did=options[label]
            device=next(d for d in st.session_state.devices if d["device_id"]==did)
            a,b,c,d=st.columns(4)
            with a:
                if st.button("Set Online",use_container_width=True): device["status"]="ONLINE"; device["last_seen"]=now(); st.rerun()
            with b:
                if st.button("Set Warning",use_container_width=True): device["status"]="WARNING"; st.rerun()
            with c:
                if st.button("Set Offline",use_container_width=True): device["status"]="OFFLINE"; st.rerun()
            with d:
                if st.button("Remove Device",use_container_width=True): st.session_state.devices=[x for x in st.session_state.devices if x["device_id"]!=did]; st.rerun()
    with t2:
        with st.form("register_device"):
            name=st.text_input("Device name",placeholder="Bedroom Air Monitor")
            kind=st.selectbox("Device type",["Indoor Air Monitor","Outdoor Air Monitor","Industrial Air Monitor","Portable Air Monitor","Humidity Monitor"])
            location=st.text_input("Location",placeholder="Bedroom")
            a,b=st.columns(2)
            with a: lat=st.number_input("Latitude",-90.0,90.0,22.5726,format="%.6f")
            with b: lon=st.number_input("Longitude",-180.0,180.0,88.3639,format="%.6f")
            submitted=st.form_submit_button("Register Device",use_container_width=True)
            if submitted:
                ok,result=register_device(name,kind,location,lat,lon)
                if ok: st.success(f"Device registered: {result}"); st.rerun()
                else: st.error(result)
    with t3:
        st.markdown("#### Bluetooth Low Energy Integration")
        st.write("Real BLE requires compatible hardware, Bluetooth permissions, service UUID, characteristic UUID and documented payload format.")
        st.warning("This application does not claim that a physical BLE sensor is connected. Demo devices use SIMULATOR mode.")
        st.markdown("- Compatible BLE sensor\n- Enabled Bluetooth adapter\n- Correct service and characteristic UUIDs\n- Payload decoding specification\n- Hardware-specific reconnect handling")

# 14. AIR QUALITY MAP
def page_map():
    header("Air Quality Map","Explore registered device locations and latest readings.","🗺️")
    rows=[]; hist=history_df()
    for d in st.session_state.devices:
        part=hist[hist["device_id"]==d["device_id"]] if "device_id" in hist.columns else pd.DataFrame()
        if part.empty: aqi=pm25=humidity=None
        else:
            r=part.sort_values("timestamp").iloc[-1]; aqi=integer(r.get("aqi")); pm25=num(r.get("pm25")); humidity=num(r.get("humidity"))
        rows.append({"device_id":d["device_id"],"device_name":d["name"],"location":d["location"],"status":d["status"],"latitude":d["latitude"],"longitude":d["longitude"],"aqi":aqi,"pm25":pm25,"humidity":humidity})
    df=pd.DataFrame(rows)
    st.info("Markers show registered device coordinates, not a verified regional pollution network.")
    st.metric("Mapped Devices",len(df)); st.dataframe(df,use_container_width=True,hide_index=True)
    if df.empty: return
    if FOLIUM:
        fmap=folium.Map(location=[df.latitude.mean(),df.longitude.mean()],zoom_start=st.session_state.map_zoom)
        for _,r in df.iterrows():
            colour="green" if r.status=="ONLINE" else "orange" if r.status=="WARNING" else "red"
            popup=f"Device: {r.device_name}<br>Location: {r.location}<br>Status: {r.status}<br>Estimated AQI: {r.aqi}"
            folium.Marker([r.latitude,r.longitude],tooltip=r.device_name,popup=popup,icon=folium.Icon(color=colour)).add_to(fmap)
        st_folium(fmap,use_container_width=True,height=520,returned_objects=[])
    else:
        st.caption("Folium unavailable; using Streamlit map.")
        st.map(df.rename(columns={"latitude":"lat","longitude":"lon"})[["lat","lon"]],zoom=st.session_state.map_zoom)

# 15. HEALTH ADVISORY
def page_health():
    header("Health Advisory","General environmental exposure and humidity information.","🩺")
    reading=latest_reading()
    if not reading: st.info("No sensor data."); return
    aqi=integer(reading.get("aqi")); humidity=num(reading.get("humidity")); category,_,advice=aqi_category(aqi); hcat,hadvice=humidity_category(humidity)
    a,b=st.columns(2)
    with a:
        st.metric("Estimated PM2.5 AQI",aqi); st.subheader(category); st.write(advice)
        st.markdown("**General guidance**\n- Check official local air-quality information.\n- Reduce prolonged outdoor exertion when pollution is elevated.\n- Avoid unnecessary smoke and dust exposure.\n- Follow local public-health announcements.")
    with b:
        st.metric("Relative Humidity",f"{humidity:.1f}%"); st.subheader(hcat); st.write(hadvice)
        st.markdown("**Indoor checks**\n- Check for condensation.\n- Investigate leaks and persistent dampness.\n- Ventilate when outdoor conditions allow.\n- Keep humidifiers clean.")
    st.warning("Educational information only; not medical advice or diagnosis. The AQI shown is a simplified PM2.5 estimate, not an official multi-pollutant AQI.")

# 16. ANALYTICS AND FORECASTING
def make_forecast(df,metric,horizon=24):
    if df.empty or metric not in df.columns or "timestamp" not in df.columns: return pd.DataFrame()
    work=df[["timestamp",metric]].copy(); work["timestamp"]=pd.to_datetime(work["timestamp"],errors="coerce"); work[metric]=pd.to_numeric(work[metric],errors="coerce"); work=work.dropna().sort_values("timestamp")
    if len(work)<3: return pd.DataFrame()
    x=(work.timestamp-work.timestamp.min()).dt.total_seconds().to_numpy()/3600; y=work[metric].to_numpy(); future=np.arange(x.max()+1,x.max()+horizon+1)
    if SKLEARN:
        model=LinearRegression(); model.fit(x.reshape(-1,1),y); pred=model.predict(future.reshape(-1,1))
    else:
        slope,intercept=np.polyfit(x,y,1); pred=slope*future+intercept
    last=work.timestamp.max()
    return pd.DataFrame({"timestamp":[last+timedelta(hours=i) for i in range(1,horizon+1)],"forecast":np.maximum(pred,0)})

def page_analytics():
    header("Analytics","Explore historical measurements and simple trend projections.","📊")
    df=history_df()
    if df.empty: st.info("No history available."); return
    df["timestamp"]=pd.to_datetime(df["timestamp"],errors="coerce"); valid=df.timestamp.dropna()
    if not valid.empty:
        a,b=st.columns(2)
        with a: start=st.date_input("Start date",valid.min().date())
        with b: end=st.date_input("End date",valid.max().date())
        if start>end: st.error("Start date must not be after end date."); return
        df=df[(df.timestamp.dt.date>=start)&(df.timestamp.dt.date<=end)]
    if df.empty: st.warning("No readings match the filter."); return
    st.metric("Records Analyzed",len(df))
    section("Descriptive Statistics")
    numeric=df.select_dtypes(include=np.number)
    if not numeric.empty: st.dataframe(numeric.describe().T,use_container_width=True)
    section("Environmental Trends")
    selected=st.multiselect("Metrics",["temperature","humidity","pm25","pm10","aqi"],default=["temperature","humidity"])
    if selected: multi_chart(df,selected)
    section("Correlation Matrix")
    if numeric.shape[1]>=2:
        corr=numeric.corr()
        if PLOTLY:
            fig=px.imshow(corr,text_auto=".2f",color_continuous_scale="RdBu_r",zmin=-1,zmax=1); st.plotly_chart(fig,use_container_width=True)
        else: st.dataframe(corr,use_container_width=True)
    else: st.info("At least two numeric metrics are required.")
    section("Daily Averages")
    daily=df.set_index("timestamp")[[c for c in ["temperature","humidity","pm25","pm10","aqi"] if c in df.columns]].resample("D").mean().dropna(how="all").reset_index()
    st.dataframe(daily,use_container_width=True,hide_index=True)
    section("Simple Linear Forecast")
    metrics=[m for m in ["temperature","humidity","pm25","pm10"] if m in df.columns]
    if metrics:
        a,b=st.columns(2)
        with a: metric=st.selectbox("Forecast metric",metrics)
        with b: horizon=st.slider("Forecast horizon (hours)",1,72,24)
        forecast=make_forecast(df,metric,horizon)
        if forecast.empty: st.info("At least three valid readings are required.")
        else:
            if PLOTLY:
                fig=go.Figure(); fig.add_trace(go.Scatter(x=df.timestamp,y=df[metric],mode="lines",name="Historical")); fig.add_trace(go.Scatter(x=forecast.timestamp,y=forecast.forecast,mode="lines",name="Linear projection",line={"dash":"dash"})); fig.update_layout(title=f"{metric.upper()} Projection",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#d7e3f0"); st.plotly_chart(fig,use_container_width=True)
            st.dataframe(forecast,use_container_width=True,hide_index=True)
            st.caption("Basic linear projection only; not validated for safety-critical decisions.")

# 17. REPORTS
def report_csv(df): return df.to_csv(index=False).encode("utf-8")

def report_excel(df):
    if not OPENPYXL: return None
    output=io.BytesIO()
    with pd.ExcelWriter(output,engine="openpyxl") as writer:
        df.to_excel(writer,sheet_name="Sensor Readings",index=False)
        df.select_dtypes(include=np.number).describe().T.to_excel(writer,sheet_name="Statistics")
        pd.DataFrame(st.session_state.devices).to_excel(writer,sheet_name="Devices",index=False)
    output.seek(0); return output.getvalue()

def report_pdf(df):
    if not REPORTLAB: return None
    output=io.BytesIO(); doc=SimpleDocTemplate(output,pagesize=A4); styles=getSampleStyleSheet()
    story=[Paragraph(APP_NAME,styles["Title"]),Spacer(1,10),Paragraph(st.session_state.report_title,styles["Heading2"]),Paragraph(f"Generated: {now():%d %B %Y %H:%M}",styles["Normal"]),Spacer(1,12)]
    data=[["Metric","Average","Minimum","Maximum"]]
    for col in df.select_dtypes(include=np.number).columns:
        s=df[col].dropna()
        if not s.empty: data.append([col,f"{s.mean():.2f}",f"{s.min():.2f}",f"{s.max():.2f}"])
    table=Table(data,repeatRows=1); table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#17334F")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.5,colors.grey),("PADDING",(0,0),(-1,-1),6)])); story.append(table); story.append(Spacer(1,12)); story.append(Paragraph("Data may be simulated or imported. AQI is a simplified PM2.5 estimate.",styles["Italic"])); doc.build(story); output.seek(0); return output.getvalue()

def page_reports():
    header("Reports","Export sensor readings and summary statistics.","📄")
    df=history_df(); st.text_input("Report title",key="report_title"); st.metric("Available Records",len(df)); readings_table(df,25)
    a,b,c=st.columns(3)
    with a: st.download_button("Download CSV",report_csv(df),"air_humid_pro_report.csv","text/csv",use_container_width=True)
    with b:
        x=report_excel(df)
        if x is not None: st.download_button("Download Excel",x,"air_humid_pro_report.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
        else: st.button("Excel unavailable",disabled=True,use_container_width=True)
    with c:
        p=report_pdf(df)
        if p is not None: st.download_button("Download PDF",p,"air_humid_pro_report.pdf","application/pdf",use_container_width=True)
        else: st.button("PDF unavailable",disabled=True,use_container_width=True)
    st.caption("Excel requires openpyxl; PDF requires reportlab.")

# 18. NOTIFICATIONS
def page_notifications():
    header("Notifications","Review sensor alerts and application events.","🔔")
    items=st.session_state.notifications; a,b=st.columns(2); a.metric("Total",len(items)); b.metric("Unread",sum(not n["read"] for n in items))
    a,b=st.columns(2)
    with a:
        if st.button("Mark All as Read",use_container_width=True):
            for n in st.session_state.notifications: n["read"]=True
            st.rerun()
    with b:
        if st.button("Clear Notifications",use_container_width=True): st.session_state.notifications=[]; st.rerun()
    if not items: st.success("No notifications."); return
    for item in items:
        with st.container(border=True):
            a,b=st.columns([4,1])
            with a: st.markdown(f"**{item['title']}**"); st.write(item["message"]); st.caption(f"{time_text(item['time'])} · {'Read' if item['read'] else 'Unread'}")
            with b:
                if not item["read"] and st.button("Mark Read",key=f"read_{item['id']}"): item["read"]=True; st.rerun()

# 19. CSV IMPORT AND DATA EXPORT
def page_import():
    header("Data Import","Upload historical sensor readings from CSV.","📥")
    st.write("Required columns: temperature, humidity, pm25, pm10. Optional: timestamp, device_id, device_name, location.")
    uploaded=st.file_uploader("Choose CSV file",type=["csv"])
    if uploaded is None: st.info("Choose a CSV file to preview it."); return
    try:
        df=pd.read_csv(uploaded); df.columns=[str(c).strip().lower().replace(" ","_") for c in df.columns]
        aliases={"temp":"temperature","relative_humidity":"humidity","pm_2_5":"pm25","pm_10":"pm10","datetime":"timestamp","date_time":"timestamp"}; df=df.rename(columns=aliases)
        required=["temperature","humidity","pm25","pm10"]; missing=[c for c in required if c not in df.columns]
        if missing: st.error("Missing columns: "+", ".join(missing)); return
        for col in required: df[col]=pd.to_numeric(df[col],errors="coerce")
        if "timestamp" in df.columns: df["timestamp"]=pd.to_datetime(df["timestamp"],errors="coerce")
        else: df["timestamp"]=pd.date_range(end=now(),periods=len(df),freq="h")
        df=df.dropna(subset=required)
        if df.empty: st.error("No valid rows."); return
        df["aqi"]=df["pm25"].apply(estimate_pm25_aqi); df["source"]="CSV IMPORT"
        for col,default in [("device_id","CSV-IMPORT"),("device_name","Imported Sensor"),("location","Imported Location")]:
            if col not in df.columns: df[col]=default
        st.success(f"Validated {len(df)} records."); st.dataframe(df.head(30),use_container_width=True,hide_index=True)
        if st.button("Add Imported Readings to Session",use_container_width=True):
            st.session_state.history=pd.concat([history_df(),df],ignore_index=True).tail(10000).reset_index(drop=True); st.session_state.data_source="CSV Upload"; activity(f"Imported {len(df)} records","DATA"); notify("CSV import complete",f"{len(df)} records added.","success"); st.success("Import completed."); st.rerun()
    except Exception as exc: logger.exception("CSV import failed"); st.error(f"CSV import failed: {exc}")

def page_export():
    header("Data Export","Download and manage session sensor data.","📤")
    df=history_df(); st.metric("Stored Readings",len(df))
    if df.empty: st.info("No data to export."); return
    st.dataframe(df.head(30),use_container_width=True,hide_index=True)
    st.download_button("Export All Readings as CSV",report_csv(df),"air_humid_pro_all_readings.csv","text/csv",use_container_width=True)
    st.warning("Resetting demonstration data replaces current session history.")
    if st.button("Reset Demonstration Data",use_container_width=True):
        st.session_state.history=sample_history(); st.session_state.devices=default_devices(); st.session_state.notifications=[]; activity("Demo data reset","SYSTEM"); st.rerun()

# 20. SETTINGS
def page_settings():
    header("Settings","Configure location, thresholds and backend URL.","⚙️")
    t1,t2,t3=st.tabs(["General","Alert Thresholds","Backend"])
    with t1:
        st.text_input("City",key="city"); st.text_input("Country",key="country")
        a,b=st.columns(2)
        with a: st.number_input("Latitude",-90.0,90.0,key="latitude",format="%.6f")
        with b: st.number_input("Longitude",-180.0,180.0,key="longitude",format="%.6f")
        st.selectbox("Temperature unit",["Celsius","Fahrenheit"],key="temperature_unit")
        if st.button("Save General Settings"): activity("General settings updated","SETTINGS"); st.success("Saved for this session.")
    with t2:
        st.number_input("Humidity threshold (%)",0.0,100.0,key="humidity_warning"); st.number_input("PM2.5 threshold (µg/m³)",0.0,1000.0,key="pm25_warning"); st.number_input("PM10 threshold (µg/m³)",0.0,2000.0,key="pm10_warning"); st.number_input("Estimated AQI threshold",0,500,key="aqi_warning")
        if st.button("Save Alert Thresholds"): activity("Alert thresholds updated","SETTINGS"); st.success("Thresholds saved.")
    with t3:
        st.text_input("Backend base URL",key="backend_url",placeholder="http://127.0.0.1:8000")
        st.info("Use the FastAPI base URL only. The app checks /api/gateway/health and /api/health-check automatically.")
        st.caption("For Streamlit Community Cloud, use your deployed backend's public HTTPS URL. 127.0.0.1 points to the cloud container, not your home computer.")
        st.code("AIRHUMID_API_URL=https://your-deployed-backend.example.com",language="bash")
        st.warning("Keep gateway tokens and API keys in environment variables or Streamlit secrets. Never commit .env or secrets to GitHub.")

# 21. BACKEND CHECK AND DIAGNOSTICS
def page_backend():
    header("Backend Status", "Check the Air Humid Pro FastAPI and hardware gateway.", "🖥️")
    url = st.session_state.backend_url.strip().rstrip("/")
    if not url:
        st.warning("Configure the backend base URL in Settings → Backend first.")
        st.code("http://127.0.0.1:8000", language="text")
        return
    st.caption(f"Backend base URL: {url}")
    if st.button("Test Backend Connection", use_container_width=True):
        if not REQUESTS:
            st.error("The requests package is missing. Install it with: python -m pip install requests")
            return
        checks = [
            ("Hardware Gateway", f"{url}/api/gateway/health"),
            ("Application API", f"{url}/api/health-check"),
            ("Root API", f"{url}/"),
        ]
        any_online = False
        for label, endpoint in checks:
            try:
                response = requests.get(endpoint, timeout=6)
                if response.ok:
                    any_online = True
                    st.success(f"{label}: online (HTTP {response.status_code})")
                    try:
                        st.json(response.json())
                    except ValueError:
                        st.code(response.text[:500])
                else:
                    st.warning(f"{label}: HTTP {response.status_code}")
            except requests.RequestException as exc:
                st.caption(f"{label}: {exc}")
        if any_online:
            st.info("Backend connectivity is working. This check verifies service health; it does not yet import database readings into the dashboard.")
        else:
            st.error("No configured health endpoint responded. Check that FastAPI is running and the URL is reachable from this machine.")

def page_diagnostics():
    header("System Diagnostics","Inspect runtime and installed dependencies.","🧰")
    details={"Application":APP_NAME,"Version":APP_VERSION,"Python":os.sys.version.split()[0],"Working directory":str(BASE_DIR),"Data directory":str(DATA_DIR),"Log file":str(LOG_DIR/"air_humid_pro.log"),"Stored readings":len(history_df()),"Data source":st.session_state.data_source}
    st.dataframe(pd.DataFrame([{"Property":k,"Value":v} for k,v in details.items()]),use_container_width=True,hide_index=True)
    deps={"Streamlit":True,"Pandas":True,"NumPy":True,"Plotly":PLOTLY,"Folium":FOLIUM,"Scikit-learn":SKLEARN,"OpenPyXL":OPENPYXL,"ReportLab":REPORTLAB,"Requests":REQUESTS}
    st.dataframe(pd.DataFrame([{"Library":k,"Available":"Yes" if v else "No"} for k,v in deps.items()]),use_container_width=True,hide_index=True)
    section("Recent Activity"); st.dataframe(pd.DataFrame(st.session_state.activity),use_container_width=True,hide_index=True)

# 22. HELP AND ABOUT
def page_help():
    header("Help and User Guide","Learn how to use Air Humid Pro.","❓")
    with st.expander("Generate sensor readings"): st.write("Open Live Monitoring and click Generate New Reading. Default values are simulated.")
    with st.expander("Register a sensor"): st.write("Open Device Management, select Add Device and submit device details.")
    with st.expander("Import CSV"): st.write("Upload a CSV containing temperature, humidity, pm25 and pm10 columns.")
    with st.expander("Export reports"): st.write("Open Reports. Excel requires openpyxl and PDF requires reportlab.")
    with st.expander("Bluetooth support"): st.write("Actual BLE requires a compatible device and correct service UUID, characteristic UUID and payload format.")
    with st.expander("AQI method"): st.write("The app uses a simplified PM2.5-based estimate, not an official multi-pollutant AQI.")

def page_about():
    header("About Air Humid Pro","Smart air quality and humidity monitoring platform.","ℹ️")
    st.write("Air Humid Pro is a Python and Streamlit dashboard for displaying environmental sensor readings, monitoring particulate matter and humidity, analyzing history and exporting reports.")
    section("Main Features")
    for feature in ["Graphical dashboard","Temperature and humidity monitoring","PM2.5 and PM10","Simplified PM2.5 AQI estimate","Device records","Location map","Health information","Historical analytics","Basic trend projection","CSV import and export","Excel and PDF reports","Notifications","Backend health check","Gateway health monitoring"]: st.markdown(f"- {feature}")
    section("Technology Stack")
    st.dataframe(pd.DataFrame([{"Layer":"Application","Technology":"Python, Streamlit"},{"Layer":"Data","Technology":"Pandas, NumPy"},{"Layer":"Charts","Technology":"Plotly"},{"Layer":"Maps","Technology":"Folium"},{"Layer":"Forecast","Technology":"Scikit-learn"},{"Layer":"Excel","Technology":"OpenPyXL"},{"Layer":"PDF","Technology":"ReportLab"},{"Layer":"Optional API","Technology":"FastAPI"}]),use_container_width=True,hide_index=True)
    st.info("Hardware architecture: sensor → local gateway → FastAPI /api/gateway/readings → database. This Streamlit dashboard currently keeps its own session/CSV history; backend health checks do not automatically synchronize database readings into this page.")
    st.warning("Simulated readings are not physical measurements. Use calibrated hardware and validation before real-world monitoring.")

# 23. NAVIGATION ROUTER
PAGES=["Overview","Live Monitoring","Device Management","Air Quality Map","Health Advisory","Analytics","Reports","Notifications","Data Import","Data Export","Settings","Backend Status","System Diagnostics","Help","About"]
ICONS={"Overview":"🏠","Live Monitoring":"📡","Device Management":"🔌","Air Quality Map":"🗺️","Health Advisory":"🩺","Analytics":"📊","Reports":"📄","Notifications":"🔔","Data Import":"📥","Data Export":"📤","Settings":"⚙️","Backend Status":"🖥️","System Diagnostics":"🧰","Help":"❓","About":"ℹ️"}
ROUTES={"Overview":page_overview,"Live Monitoring":page_live,"Device Management":page_devices,"Air Quality Map":page_map,"Health Advisory":page_health,"Analytics":page_analytics,"Reports":page_reports,"Notifications":page_notifications,"Data Import":page_import,"Data Export":page_export,"Settings":page_settings,"Backend Status":page_backend,"System Diagnostics":page_diagnostics,"Help":page_help,"About":page_about}

def render_sidebar():
    with st.sidebar:
        st.markdown("<div style='padding:12px 6px 18px;border-bottom:1px solid #243a54'><div style='font-size:1.5rem;font-weight:850;color:#35c6f4'>🌫️ AIR HUMID PRO</div><div style='font-size:.75rem;color:#9aaec4'>Smart Environmental Monitoring</div></div>",unsafe_allow_html=True)
        st.markdown("### Navigation")
        current=st.session_state.selected_page; index=PAGES.index(current) if current in PAGES else 0
        selected=st.radio("Navigate",PAGES,index=index,format_func=lambda x:f"{ICONS[x]}  {x}",label_visibility="collapsed",key="navigation_radio")
        st.session_state.selected_page=selected
        st.divider(); online=sum(d["status"]=="ONLINE" for d in st.session_state.devices); unread=sum(not n["read"] for n in st.session_state.notifications)
        st.markdown("#### System Status"); st.caption(f"🟢 Online devices: {online}/{len(st.session_state.devices)}"); st.caption(f"🔔 Unread notifications: {unread}"); st.caption(f"📊 Source: {st.session_state.data_source}"); st.divider(); st.caption(f"{APP_NAME} v{APP_VERSION}")

def render_refresh():
    with st.sidebar:
        st.divider(); st.markdown("#### Refresh"); st.checkbox("Enable auto refresh",key="auto_refresh")
        if st.session_state.auto_refresh:
            st.session_state.refresh_seconds=st.slider("Refresh interval (seconds)",5,60,st.session_state.refresh_seconds)
            try:
                from streamlit_autorefresh import st_autorefresh
                st_autorefresh(interval=st.session_state.refresh_seconds*1000,key="ahp_refresh")
            except ImportError: st.caption("Install streamlit-autorefresh for automatic refresh.")
        if st.button("Refresh Now",use_container_width=True): st.rerun()

def footer():
    st.markdown(f"<div class='ahp-footer'><strong>{APP_NAME}</strong> · Version {APP_VERSION}<br>Smart Air Quality and Humidity Monitoring Platform<br>Educational and demonstration use. Verify measurements using calibrated instruments.</div>",unsafe_allow_html=True)

# 24. MAIN ENTRY POINT - INITIALIZATION HAPPENS HERE, NOT AT MODULE LEVEL
def main():
    """Initialize state after definitions, then render the selected page."""
    initialize_state()
    logger.info("%s v%s started",APP_NAME,APP_VERSION)
    render_sidebar()
    render_refresh()
    page=st.session_state.selected_page
    try:
        ROUTES.get(page,page_overview)()
    except Exception as exc:
        logger.exception("Page rendering error: %s",page)
        st.error("An error occurred while rendering this page.")
        st.code(str(exc))
        st.info("Open System Diagnostics. If the issue continues, share the terminal traceback.")
    footer()

# =============================================================================
# 28. ADVANCED DATA QUALITY AND VALIDATION UTILITIES
# =============================================================================

def validate_dataframe_schema(dataframe):
    """Validate that a dataframe has the minimum sensor schema."""
    required = ["temperature", "humidity", "pm25", "pm10"]
    if dataframe is None:
        return False, ["No dataframe was supplied."]
    missing = [column for column in required if column not in dataframe.columns]
    if missing:
        return False, [f"Missing required column: {column}" for column in missing]
    return True, []


def coerce_sensor_columns(dataframe):
    """Convert supported sensor columns to numeric values safely."""
    df = dataframe.copy()
    numeric_columns = [
        "temperature", "humidity", "pm25", "pm10",
        "aqi", "co2", "pressure", "latitude", "longitude",
    ]
    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")
    return df


def normalize_sensor_timestamps(dataframe):
    """Normalize timestamp values and remove rows with invalid timestamps."""
    df = dataframe.copy()
    if "timestamp" not in df.columns:
        df["timestamp"] = pd.date_range(
            end=now(), periods=len(df), freq="h"
        )
    df["timestamp"] = pd.to_datetime(
        df["timestamp"], errors="coerce"
    )
    return df.dropna(subset=["timestamp"])


def validate_sensor_ranges(dataframe):
    """Return row-level warnings for values outside plausible ranges."""
    warnings = []
    if dataframe is None or dataframe.empty:
        return ["No sensor records are available."]
    checks = {
        "temperature": (-40, 85),
        "humidity": (0, 100),
        "pm25": (0, 2000),
        "pm10": (0, 3000),
        "co2": (250, 10000),
        "pressure": (800, 1200),
    }
    for column, (minimum, maximum) in checks.items():
        if column not in dataframe.columns:
            continue
        values = pd.to_numeric(dataframe[column], errors="coerce")
        invalid_count = int(
            ((values < minimum) | (values > maximum)).sum()
        )
        if invalid_count:
            warnings.append(
                f"{column} has {invalid_count} value(s) outside "
                f"the broad plausibility range {minimum} to {maximum}."
            )
    return warnings


def calculate_completeness(dataframe):
    """Calculate percentage of non-null values across the dataframe."""
    if dataframe is None or dataframe.empty:
        return 0.0
    total_cells = dataframe.shape[0] * dataframe.shape[1]
    if total_cells == 0:
        return 0.0
    populated = int(dataframe.notna().sum().sum())
    return round(populated / total_cells * 100, 2)


def calculate_metric_completeness(dataframe):
    """Calculate non-null percentage for each important sensor field."""
    fields = [
        "temperature", "humidity", "pm25", "pm10",
        "co2", "pressure", "timestamp",
    ]
    result = {}
    if dataframe is None or dataframe.empty:
        return result
    for field in fields:
        if field in dataframe.columns:
            result[field] = round(
                dataframe[field].notna().mean() * 100, 2
            )
    return result


def remove_duplicate_readings(dataframe):
    """Remove duplicate rows using reading identifiers or sensor timestamps."""
    df = dataframe.copy()
    if "reading_id" in df.columns:
        return df.drop_duplicates(subset=["reading_id"], keep="last")
    keys = [
        field for field in ["device_id", "timestamp"]
        if field in df.columns
    ]
    if len(keys) == 2:
        return df.drop_duplicates(subset=keys, keep="last")
    return df.drop_duplicates(keep="last")


def detect_metric_outliers(dataframe, metric, method="iqr"):
    """Return rows flagged as statistical outliers for a selected metric."""
    if dataframe is None or dataframe.empty or metric not in dataframe.columns:
        return pd.DataFrame()
    df = dataframe.copy()
    values = pd.to_numeric(df[metric], errors="coerce")
    valid = values.dropna()
    if len(valid) < 4:
        return pd.DataFrame()
    if method == "zscore":
        standard_deviation = valid.std()
        if standard_deviation == 0 or pd.isna(standard_deviation):
            return pd.DataFrame()
        score = (values - valid.mean()) / standard_deviation
        return df[score.abs() > 3].assign(outlier_score=score[score.abs() > 3])
    q1 = valid.quantile(0.25)
    q3 = valid.quantile(0.75)
    spread = q3 - q1
    lower = q1 - 1.5 * spread
    upper = q3 + 1.5 * spread
    return df[(values < lower) | (values > upper)].copy()


def rolling_metric_statistics(dataframe, metric, window=5):
    """Calculate rolling mean and standard deviation."""
    if dataframe is None or dataframe.empty or metric not in dataframe.columns:
        return pd.DataFrame()
    df = dataframe.copy()
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.sort_values("timestamp")
    values = pd.to_numeric(df[metric], errors="coerce")
    window = max(2, integer(window, 5))
    df[f"{metric}_rolling_mean"] = values.rolling(
        window=window, min_periods=1
    ).mean()
    df[f"{metric}_rolling_std"] = values.rolling(
        window=window, min_periods=2
    ).std()
    return df


def chart_line(dataframe, metric, title="Metric trend"):
    """Render a metric time-series chart with a rolling-mean overlay."""
    if dataframe is None or dataframe.empty or metric not in dataframe.columns:
        st.info("Not enough data is available to draw this chart.")
        return

    plot_df = dataframe.copy()
    plot_df[metric] = pd.to_numeric(plot_df[metric], errors="coerce")
    plot_df = plot_df.dropna(subset=[metric])

    if plot_df.empty:
        st.info("No valid numeric readings are available for this chart.")
        return

    x_column = "timestamp" if "timestamp" in plot_df.columns else None
    if x_column:
        plot_df[x_column] = pd.to_datetime(plot_df[x_column], errors="coerce")
        plot_df = plot_df.dropna(subset=[x_column]).sort_values(x_column)
        if plot_df.empty:
            x_column = None

    if x_column is None:
        plot_df = plot_df.reset_index(drop=True)
        plot_df["_reading_number"] = np.arange(1, len(plot_df) + 1)
        x_column = "_reading_number"

    rolling_mean = f"{metric}_rolling_mean"
    if rolling_mean not in plot_df.columns:
        plot_df[rolling_mean] = plot_df[metric].rolling(
            window=min(8, max(2, len(plot_df))), min_periods=1
        ).mean()

    if PLOTLY and px is not None:
        fig = px.line(
            plot_df,
            x=x_column,
            y=metric,
            title=title,
            labels={x_column: "Time" if x_column == "timestamp" else "Reading",
                    metric: metric.replace("_", " ").title()},
            markers=True,
        )
        fig.add_scatter(
            x=plot_df[x_column],
            y=plot_df[rolling_mean],
            mode="lines",
            name="Rolling mean",
            line={"dash": "dash"},
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin={"l": 10, "r": 10, "t": 55, "b": 10},
            legend_title_text="",
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        chart_data = plot_df.set_index(x_column)[[metric, rolling_mean]]
        st.line_chart(chart_data, use_container_width=True)


def calculate_rate_of_change(dataframe, metric):
    """Calculate the difference between consecutive sensor readings."""
    if dataframe is None or dataframe.empty or metric not in dataframe.columns:
        return pd.DataFrame()
    df = dataframe.copy()
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.sort_values("timestamp")
    df[f"{metric}_change"] = pd.to_numeric(
        df[metric], errors="coerce"
    ).diff()
    return df


def summarize_sensor_period(dataframe, metric, period="D"):
    """Aggregate a metric using a pandas time frequency."""
    if dataframe is None or dataframe.empty:
        return pd.DataFrame()
    if metric not in dataframe.columns or "timestamp" not in dataframe.columns:
        return pd.DataFrame()
    df = dataframe[["timestamp", metric]].copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df[metric] = pd.to_numeric(df[metric], errors="coerce")
    df = df.dropna().set_index("timestamp")
    return df[metric].resample(period).agg(
        ["mean", "min", "max", "median", "count"]
    ).reset_index()


def compare_devices(dataframe, metric):
    """Compare average values across registered devices."""
    if dataframe is None or dataframe.empty:
        return pd.DataFrame()
    if metric not in dataframe.columns or "device_name" not in dataframe.columns:
        return pd.DataFrame()
    return (
        dataframe.groupby("device_name")[metric]
        .agg(["mean", "min", "max", "count"])
        .reset_index()
        .sort_values("mean", ascending=False)
    )


def filter_by_device(dataframe, device_id):
    """Filter readings for one device identifier."""
    if dataframe is None or dataframe.empty:
        return pd.DataFrame()
    if device_id in (None, "", "All devices"):
        return dataframe.copy()
    if "device_id" not in dataframe.columns:
        return pd.DataFrame()
    return dataframe[dataframe["device_id"] == device_id].copy()


def filter_by_period(dataframe, start_date, end_date):
    """Filter sensor readings between inclusive dates."""
    if dataframe is None or dataframe.empty or "timestamp" not in dataframe.columns:
        return pd.DataFrame()
    df = dataframe.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
    return df[(df["timestamp"] >= start) & (df["timestamp"] <= end)]


# =============================================================================
# 29. SENSOR CALIBRATION AND UNIT CONVERSION
# =============================================================================

def calibrate_value(raw_value, offset=0.0, scale=1.0):
    """Apply a simple linear calibration transform."""
    return number(raw_value) * number(scale, 1.0) + number(offset)


def calibrate_reading(reading, calibration):
    """Return a copy of a reading with configured offsets and scales applied."""
    result = dict(reading)
    for metric in ["temperature", "humidity", "pm25", "pm10", "co2", "pressure"]:
        settings = calibration.get(metric, {})
        if metric in result:
            result[metric] = calibrate_value(
                result[metric],
                settings.get("offset", 0.0),
                settings.get("scale", 1.0),
            )
    if "pm25" in result:
        result["aqi"] = estimate_pm25_aqi(result["pm25"])
    result["calibration_applied"] = True
    return result


def celsius_to_fahrenheit(value):
    """Convert Celsius to Fahrenheit."""
    return number(value) * 9 / 5 + 32


def fahrenheit_to_celsius(value):
    """Convert Fahrenheit to Celsius."""
    return (number(value) - 32) * 5 / 9


def fahrenheit_display(value):
    """Format a temperature using the selected display unit."""
    celsius = number(value)
    if st.session_state.get("temperature_unit", "Celsius") == "Fahrenheit":
        return f"{celsius_to_fahrenheit(celsius):.1f} °F"
    return f"{celsius:.1f} °C"


def humidity_dew_point(temperature_c, relative_humidity):
    """Estimate dew point using the Magnus approximation."""
    temperature = number(temperature_c)
    humidity = clamp(number(relative_humidity), 1, 100)
    a = 17.625
    b = 243.04
    gamma = math.log(humidity / 100) + (
        a * temperature / (b + temperature)
    )
    return b * gamma / (a - gamma)


def absolute_humidity(temperature_c, relative_humidity):
    """Estimate absolute humidity in grams per cubic metre."""
    temperature = number(temperature_c)
    humidity = clamp(number(relative_humidity), 0, 100)
    saturation_vapour_pressure = 6.112 * math.exp(
        (17.67 * temperature) / (temperature + 243.5)
    )
    vapour_pressure = saturation_vapour_pressure * humidity / 100
    return 216.7 * vapour_pressure / (273.15 + temperature)


def heat_index_celsius(temperature_c, relative_humidity):
    """Approximate heat index after converting to Fahrenheit."""
    temp_f = celsius_to_fahrenheit(temperature_c)
    humidity = number(relative_humidity)
    if temp_f < 80:
        return number(temperature_c)
    hi_f = (
        -42.379
        + 2.04901523 * temp_f
        + 10.14333127 * humidity
        - 0.22475541 * temp_f * humidity
        - 0.00683783 * temp_f * temp_f
        - 0.05481717 * humidity * humidity
        + 0.00122874 * temp_f * temp_f * humidity
        + 0.00085282 * temp_f * humidity * humidity
        - 0.00000199 * temp_f * temp_f * humidity * humidity
    )
    return fahrenheit_to_celsius(hi_f)


# =============================================================================
# 30. EXTENDED ENVIRONMENTAL INDICATORS
# =============================================================================

def pm_ratio(pm25, pm10):
    """Calculate PM2.5 to PM10 ratio where defined."""
    coarse = number(pm10)
    fine = number(pm25)
    if coarse <= 0:
        return None
    return fine / coarse


def particulate_description(pm25, pm10):
    """Describe the relationship between fine and coarse particulate readings."""
    ratio = pm_ratio(pm25, pm10)
    if ratio is None:
        return "PM10 is zero or unavailable; ratio cannot be calculated."
    if ratio >= 0.75:
        return "Fine particles represent a large share of measured PM10."
    if ratio >= 0.4:
        return "Fine particles represent a moderate share of measured PM10."
    return "Coarse particles represent a comparatively larger share of measured PM10."


def indoor_comfort_score(temperature, humidity):
    """Produce a simple display score for temperature and humidity comfort."""
    temp = number(temperature)
    rh = number(humidity)
    temp_score = max(0, 100 - abs(temp - 23) * 5)
    humidity_score = max(0, 100 - abs(rh - 45) * 2)
    return round((temp_score + humidity_score) / 2, 1)


def sensor_health_label(device):
    """Return a human-readable sensor status."""
    status = device.get("status", "UNKNOWN")
    battery = integer(device.get("battery", 0))
    if status == "OFFLINE":
        return "Offline"
    if battery <= 15:
        return "Low battery"
    if status == "WARNING":
        return "Needs attention"
    return "Operational"


def battery_category(battery):
    """Classify device battery level."""
    value = integer(battery)
    if value <= 15:
        return "Critical"
    if value <= 30:
        return "Low"
    if value <= 60:
        return "Moderate"
    return "Good"


def create_environment_snapshot(reading):
    """Build a compact environmental interpretation from a reading."""
    aqi = integer(reading.get("aqi"))
    humidity = number(reading.get("humidity"))
    temperature = number(reading.get("temperature"))
    category, _, aqi_advice = aqi_category(aqi)
    humidity_label, humidity_advice = humidity_category(humidity)
    return {
        "aqi": aqi,
        "aqi_category": category,
        "aqi_guidance": aqi_advice,
        "humidity": humidity,
        "humidity_category": humidity_label,
        "humidity_guidance": humidity_advice,
        "temperature": temperature,
        "temperature_category": temperature_category(temperature),
        "dew_point": round(humidity_dew_point(temperature, humidity), 2),
        "absolute_humidity": round(absolute_humidity(temperature, humidity), 2),
        "comfort_score": indoor_comfort_score(temperature, humidity),
    }


# =============================================================================
# 31. DEVICE INVENTORY UTILITIES
# =============================================================================

def find_device(device_id):
    """Find a device by its identifier."""
    for device in st.session_state.devices:
        if device["device_id"] == device_id:
            return device
    return None


def update_device_field(device_id, field, value):
    """Update one field on a registered device."""
    device = find_device(device_id)
    if device is None:
        return False
    device[field] = value
    device["last_seen"] = now()
    add_activity(
        f"Updated {field} for {device.get('name', device_id)}",
        "DEVICE",
    )
    return True


def rename_device(device_id, new_name):
    """Rename a device after validating the new name."""
    if not str(new_name).strip():
        return False, "Device name cannot be empty."
    if not update_device_field(device_id, "name", str(new_name).strip()):
        return False, "Device not found."
    return True, "Device name updated."


def set_device_status(device_id, status):
    """Set a device status from the supported status list."""
    allowed = {"ONLINE", "WARNING", "OFFLINE"}
    if status not in allowed:
        return False, "Unsupported device status."
    if not update_device_field(device_id, "status", status):
        return False, "Device not found."
    return True, f"Device status changed to {status}."


def update_device_battery(device_id, battery):
    """Update battery percentage."""
    value = integer(battery, -1)
    if not 0 <= value <= 100:
        return False, "Battery must be between 0 and 100."
    if not update_device_field(device_id, "battery", value):
        return False, "Device not found."
    return True, "Battery level updated."


def device_inventory_summary():
    """Summarize device counts and average battery."""
    devices = st.session_state.devices
    if not devices:
        return {
            "total": 0, "online": 0, "warning": 0,
            "offline": 0, "average_battery": 0,
        }
    batteries = [integer(d.get("battery")) for d in devices]
    return {
        "total": len(devices),
        "online": sum(d.get("status") == "ONLINE" for d in devices),
        "warning": sum(d.get("status") == "WARNING" for d in devices),
        "offline": sum(d.get("status") == "OFFLINE" for d in devices),
        "average_battery": round(sum(batteries) / len(batteries), 1),
    }


def export_device_inventory():
    """Create a CSV export of the device inventory."""
    return pd.DataFrame(st.session_state.devices).to_csv(
        index=False
    ).encode("utf-8")


# =============================================================================
# 32. ADVANCED NOTIFICATION UTILITIES
# =============================================================================

def unread_notifications():
    """Return unread notifications."""
    return [
        item for item in st.session_state.notifications
        if not item.get("read", False)
    ]


def notification_count_by_level():
    """Count notifications by severity."""
    counts = {"info": 0, "warning": 0, "error": 0, "success": 0}
    for item in st.session_state.notifications:
        level = item.get("level", "info")
        counts[level] = counts.get(level, 0) + 1
    return counts


def mark_notification_as_read(notification_id):
    """Mark one notification as read."""
    for item in st.session_state.notifications:
        if item["id"] == notification_id:
            item["read"] = True
            return True
    return False


def delete_notification(notification_id):
    """Delete one notification."""
    before = len(st.session_state.notifications)
    st.session_state.notifications = [
        item for item in st.session_state.notifications
        if item["id"] != notification_id
    ]
    return len(st.session_state.notifications) < before


def clear_read_notifications():
    """Remove only notifications already marked read."""
    st.session_state.notifications = [
        item for item in st.session_state.notifications
        if not item.get("read", False)
    ]


def add_threshold_notifications(reading):
    """Evaluate all configured thresholds and create notifications."""
    return evaluate_alerts(reading)


def notification_digest():
    """Create a compact summary of recent notifications."""
    items = st.session_state.notifications[:10]
    if not items:
        return "No recent notifications."
    lines = []
    for item in items:
        state = "READ" if item.get("read") else "UNREAD"
        lines.append(
            f"{timestamp_text(item['time'])} | {state} | "
            f"{item['title']}: {item['message']}"
        )
    return "\n".join(lines)


# =============================================================================
# 33. REPORT AND FILE UTILITIES
# =============================================================================

def report_dataframe():
    """Return a safe copy of the current sensor history for reports/exports."""
    dataframe = history_df()
    if dataframe.empty:
        return pd.DataFrame()
    return dataframe.copy()


def build_report_metadata(dataframe):
    """Build report metadata for a downloadable report."""
    if dataframe is None:
        dataframe = pd.DataFrame()
    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "generated_at": now().isoformat(timespec="seconds"),
        "record_count": len(dataframe),
        "data_source": st.session_state.get("data_source", "Unknown"),
        "report_title": st.session_state.get(
            "report_title", "Air Humid Pro Report"
        ),
    }


def create_json_report(dataframe):
    """Create a JSON report containing metadata and sensor records."""
    metadata = build_report_metadata(dataframe)
    records = dataframe.copy()
    if "timestamp" in records.columns:
        records["timestamp"] = records["timestamp"].astype(str)
    payload = {
        "metadata": metadata,
        "records": records.replace({np.nan: None}).to_dict(orient="records"),
    }
    import json
    return json.dumps(payload, indent=2, default=str).encode("utf-8")


def create_html_report(dataframe):
    """Create a standalone HTML report table."""
    metadata = build_report_metadata(dataframe)
    table = dataframe.to_html(
        index=False,
        classes="sensor-table",
        border=0,
        na_rep="",
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{metadata['report_title']}</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 30px; color: #183047; }}
h1 {{ color: #126f99; }}
.meta {{ color: #53697c; margin-bottom: 20px; }}
table {{ border-collapse: collapse; width: 100%; font-size: 13px; }}
th {{ background: #17334f; color: white; }}
td, th {{ padding: 8px; border: 1px solid #d4dde6; text-align: left; }}
tr:nth-child(even) {{ background: #f2f6fa; }}
</style>
</head>
<body>
<h1>{metadata['application']}</h1>
<h2>{metadata['report_title']}</h2>
<div class="meta">Generated: {metadata['generated_at']} |
Records: {metadata['record_count']} |
Source: {metadata['data_source']}</div>
{table}
</body>
</html>""".encode("utf-8")


def write_export_file(filename, content):
    """Write export content into the application's exports folder."""
    destination = EXPORT_DIR / Path(filename).name
    destination.write_bytes(content)
    return destination


def list_export_files():
    """List files created in the exports directory."""
    return sorted(
        [
            {
                "name": file.name,
                "size_bytes": file.stat().st_size,
                "modified": datetime.fromtimestamp(file.stat().st_mtime),
            }
            for file in EXPORT_DIR.iterdir()
            if file.is_file()
        ],
        key=lambda item: item["modified"],
        reverse=True,
    )


# =============================================================================
# 34. ADVANCED ANALYTICS VISUALS
# =============================================================================

def render_metric_distribution(dataframe, metric):
    """Render a histogram for a selected metric."""
    if metric not in dataframe.columns:
        st.info(f"{metric} is unavailable.")
        return
    values = pd.to_numeric(dataframe[metric], errors="coerce").dropna()
    if values.empty:
        st.info("No valid values to plot.")
        return
    if PLOTLY_AVAILABLE:
        fig = px.histogram(
            x=values,
            nbins=25,
            title=f"{metric.upper()} Distribution",
            labels={"x": metric.upper(), "y": "Frequency"},
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#d7e3f0",
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.bar_chart(values.value_counts(bins=20).sort_index())


def render_metric_boxplot(dataframe, metric):
    """Render a box plot for a metric."""
    if metric not in dataframe.columns:
        st.info(f"{metric} is unavailable.")
        return
    values = pd.to_numeric(dataframe[metric], errors="coerce").dropna()
    if values.empty:
        st.info("No valid values to plot.")
        return
    if PLOTLY_AVAILABLE:
        fig = px.box(
            x=values,
            points="outliers",
            title=f"{metric.upper()} Box Plot",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#d7e3f0",
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.write(values.describe())


def render_outlier_table(dataframe, metric):
    """Display statistical outliers for a metric."""
    outliers = detect_metric_outliers(dataframe, metric)
    if outliers.empty:
        st.success("No IQR outliers were detected for this metric.")
    else:
        st.warning(f"Detected {len(outliers)} potential outlier record(s).")
        st.dataframe(outliers, use_container_width=True, hide_index=True)


def render_analytics_explorer(dataframe):
    """Render advanced distribution and outlier analysis."""
    section("Advanced Metric Explorer")
    metrics = [
        metric for metric in [
            "temperature", "humidity", "pm25", "pm10", "co2", "pressure"
        ] if metric in dataframe.columns
    ]
    if not metrics:
        st.info("No numeric sensor metrics are available.")
        return
    metric = st.selectbox(
        "Explore metric",
        metrics,
        key="advanced_metric_explorer",
    )
    tab1, tab2, tab3 = st.tabs(["Distribution", "Box Plot", "Outliers"])
    with tab1:
        render_metric_distribution(dataframe, metric)
    with tab2:
        render_metric_boxplot(dataframe, metric)
    with tab3:
        render_outlier_table(dataframe, metric)


def render_device_comparison(dataframe):
    """Render a device-by-device comparison."""
    section("Device Comparison")
    metrics = [
        metric for metric in ["temperature", "humidity", "pm25", "pm10", "aqi"]
        if metric in dataframe.columns
    ]
    if not metrics or "device_name" not in dataframe.columns:
        st.info("Device comparison requires device names and sensor metrics.")
        return
    metric = st.selectbox(
        "Comparison metric",
        metrics,
        key="device_comparison_metric",
    )
    comparison = compare_devices(dataframe, metric)
    if comparison.empty:
        st.info("There is no device comparison data.")
        return
    st.dataframe(comparison, use_container_width=True, hide_index=True)
    if PLOTLY_AVAILABLE:
        fig = px.bar(
            comparison,
            x="device_name",
            y="mean",
            title=f"Average {metric.upper()} by Device",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#d7e3f0",
        )
        st.plotly_chart(fig, use_container_width=True)


# =============================================================================
# 35. DATA QUALITY PAGE
# =============================================================================

def page_data_quality():
    """Show data quality checks and potential outliers."""
    page_header(
        "Data Quality",
        "Inspect missing values, invalid ranges, duplicates and outliers.",
        "🧪",
    )
    df = history_df()
    if df.empty:
        st.info("No readings are available for quality checks.")
        return
    cleaned = coerce_sensor_columns(df)
    completeness = calculate_completeness(cleaned)
    unique_df = remove_duplicate_readings(cleaned)
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", len(cleaned))
    c2.metric("Completeness", f"{completeness:.1f}%")
    c3.metric("Duplicates Removed", len(cleaned) - len(unique_df))
    section("Metric Completeness")
    completeness_data = calculate_metric_completeness(cleaned)
    if completeness_data:
        st.dataframe(
            pd.DataFrame([
                {"Metric": key, "Completeness (%)": value}
                for key, value in completeness_data.items()
            ]),
            use_container_width=True,
            hide_index=True,
        )
    section("Range Validation")
    warnings = validate_sensor_ranges(cleaned)
    if warnings:
        for warning in warnings:
            st.warning(warning)
    else:
        st.success("No broad range warnings were found.")
    section("Outlier Explorer")
    render_analytics_explorer(cleaned)
    section("Duplicate-Filtered Preview")
    st.dataframe(
        unique_df.head(50),
        use_container_width=True,
        hide_index=True,
    )


# =============================================================================
# 36. ENVIRONMENTAL COMFORT PAGE
# =============================================================================

def page_environmental_comfort():
    """Display dew point, absolute humidity and comfort indicators."""
    page_header(
        "Environmental Comfort",
        "Additional indoor temperature and humidity indicators.",
        "🌡️",
    )
    reading = latest_reading()
    if not reading:
        st.info("No current sensor reading is available.")
        return
    snapshot = create_environment_snapshot(reading)
    a, b, c = st.columns(3)
    a.metric("Dew Point", f"{snapshot['dew_point']:.1f} °C")
    b.metric("Absolute Humidity", f"{snapshot['absolute_humidity']:.1f} g/m³")
    c.metric("Comfort Indicator", f"{snapshot['comfort_score']:.0f}/100")
    st.markdown(f"**Temperature condition:** {snapshot['temperature_category']}")
    st.markdown(f"**Humidity condition:** {snapshot['humidity_category']}")
    st.markdown(f"**PM2.5 AQI category:** {snapshot['aqi_category']}")
    st.write(snapshot["humidity_guidance"])
    st.write(snapshot["aqi_guidance"])
    st.caption(
        "These derived indicators are estimates for awareness and do not "
        "replace calibrated instruments or professional building assessments."
    )


# =============================================================================
# 37. DEVICE COMPARISON PAGE
# =============================================================================

def page_device_comparison():
    """Provide a dedicated device comparison page."""
    page_header(
        "Device Comparison",
        "Compare available sensor readings across registered devices.",
        "⚖️",
    )
    df = history_df()
    if df.empty:
        st.info("No historical readings are available.")
        return
    render_device_comparison(df)
    section("Device Inventory Summary")
    summary = device_inventory_summary()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Devices", summary["total"])
    c2.metric("Online", summary["online"])
    c3.metric("Offline", summary["offline"])
    c4.metric("Average Battery", f"{summary['average_battery']}%")


# =============================================================================
# 38. EXPORT CENTER PAGE
# =============================================================================

def page_export_center():
    """Provide JSON, HTML and device inventory exports."""
    page_header(
        "Export Center",
        "Download additional data formats and device inventory files.",
        "📦",
    )
    df = report_dataframe()
    if df.empty:
        st.info("No sensor data is available to export.")
        return
    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "Download JSON Report",
            data=create_json_report(df),
            file_name="air_humid_pro_report.json",
            mime="application/json",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "Download HTML Report",
            data=create_html_report(df),
            file_name="air_humid_pro_report.html",
            mime="text/html",
            use_container_width=True,
        )
    st.divider()
    st.download_button(
        "Download Device Inventory CSV",
        data=export_device_inventory(),
        file_name="air_humid_pro_devices.csv",
        mime="text/csv",
        use_container_width=True,
    )
    section("Previously Saved Exports")
    files = list_export_files()
    if files:
        st.dataframe(
            pd.DataFrame(files),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No files have been saved to the local exports folder yet.")


# =============================================================================
# 39. SENSOR CALIBRATION PAGE
# =============================================================================

def page_calibration():
    """Allow a one-reading calibration preview."""
    page_header(
        "Sensor Calibration",
        "Preview linear offset and scale adjustments for sensor values.",
        "🎛️",
    )
    reading = latest_reading()
    if not reading:
        st.info("No reading is available.")
        return
    metric = st.selectbox(
        "Metric to calibrate",
        ["temperature", "humidity", "pm25", "pm10", "co2", "pressure"],
    )
    c1, c2 = st.columns(2)
    with c1:
        offset = st.number_input("Offset", value=0.0, format="%.3f")
    with c2:
        scale = st.number_input(
            "Scale factor", min_value=0.001, value=1.0, format="%.3f"
        )
    raw = number(reading.get(metric))
    corrected = calibrate_value(raw, offset, scale)
    c1, c2 = st.columns(2)
    c1.metric("Current Value", f"{raw:.3f}")
    c2.metric("Preview Calibrated Value", f"{corrected:.3f}")
    st.warning(
        "This page previews a mathematical adjustment only. "
        "It does not calibrate the physical sensor or save calibration "
        "coefficients to hardware."
    )


# =============================================================================
# 40. APPLICATION ROUTE EXTENSIONS
# =============================================================================

EXTRA_PAGES = [
    "Data Quality",
    "Environmental Comfort",
    "Device Comparison",
    "Export Center",
    "Sensor Calibration",
]

EXTRA_PAGE_ICONS = {
    "Data Quality": "🧪",
    "Environmental Comfort": "🌡️",
    "Device Comparison": "⚖️",
    "Export Center": "📦",
    "Sensor Calibration": "🎛️",
}

EXTRA_PAGE_FUNCTIONS = {
    "Data Quality": page_data_quality,
    "Environmental Comfort": page_environmental_comfort,
    "Device Comparison": page_device_comparison,
    "Export Center": page_export_center,
    "Sensor Calibration": page_calibration,
}


# =============================================================================
# 41. EXTENDED NAVIGATION PATCH
# =============================================================================

def render_extended_sidebar():
    """Render the expanded navigation list."""
    all_pages = PAGES + EXTRA_PAGES
    with st.sidebar:
        st.markdown("#### Additional Tools")
        selected_extra = st.radio(
            "Additional tools",
            EXTRA_PAGES,
            index=(
                EXTRA_PAGES.index(st.session_state.selected_page)
                if st.session_state.selected_page in EXTRA_PAGES else None
            ),
            key="extra_navigation_radio",
            label_visibility="collapsed",
        )
        # Keep the primary navigation selection unless an extra page was chosen.
        if selected_extra and selected_extra != st.session_state.selected_page:
            # A radio's default first selection should not override the main page
            # unless the user has interacted with this control.
            if st.session_state.get("extra_navigation_active", False):
                st.session_state.selected_page = selected_extra


def render_full_navigation():
    """Render all primary and extended pages in one navigation control."""
    all_pages = PAGES + EXTRA_PAGES
    current = st.session_state.selected_page
    index = all_pages.index(current) if current in all_pages else 0
    with st.sidebar:
        st.markdown("### All Application Pages")
        selected = st.selectbox(
            "Open page",
            all_pages,
            index=index,
            format_func=lambda name: (
                f"{PAGE_ICONS.get(name, EXTRA_PAGE_ICONS.get(name, '•'))} {name}"
            ),
            key="all_pages_selector",
        )
        st.session_state.selected_page = selected


# =============================================================================
# 42. APPLICATION HEALTH SUMMARY
# =============================================================================

def application_health_summary():
    """Build a concise application health report."""
    df = history_df()
    device_summary = device_inventory_summary()
    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "history_records": len(df),
        "registered_devices": device_summary["total"],
        "online_devices": device_summary["online"],
        "unread_notifications": len(unread_notifications()),
        "data_completeness_percent": calculate_completeness(df),
        "plotly_available": PLOTLY_AVAILABLE,
        "folium_available": FOLIUM_AVAILABLE,
        "excel_export_available": OPENPYXL_AVAILABLE,
        "pdf_export_available": REPORTLAB_AVAILABLE,
    }


def page_application_health():
    """Render a compact application health report."""
    page_header(
        "Application Health",
        "Summary of dashboard state, records and optional components.",
        "💠",
    )
    summary = application_health_summary()
    st.dataframe(
        pd.DataFrame([
            {"Check": key.replace("_", " ").title(), "Value": value}
            for key, value in summary.items()
        ]),
        use_container_width=True,
        hide_index=True,
    )


# =============================================================================
# 43. REPLACE ROUTING WITH THE COMPLETE PAGE SET
# =============================================================================

# Compatibility bridge: the base application uses ROUTES, PAGES and ICONS.
# Build the extension dictionaries from those real base definitions.
PAGE_FUNCTIONS = dict(ROUTES)
PAGE_ICONS = dict(ICONS)

# The extended pages use these descriptive aliases.
page_header = header
PLOTLY_AVAILABLE = PLOTLY
FOLIUM_AVAILABLE = FOLIUM
OPENPYXL_AVAILABLE = OPENPYXL
REPORTLAB_AVAILABLE = REPORTLAB
REQUESTS_AVAILABLE = REQUESTS
SKLEARN_AVAILABLE = SKLEARN

PAGE_FUNCTIONS.update(EXTRA_PAGE_FUNCTIONS)
PAGE_FUNCTIONS["Application Health"] = page_application_health
PAGES.extend(EXTRA_PAGES)
PAGES.append("Application Health")
PAGE_ICONS.update(EXTRA_PAGE_ICONS)
PAGE_ICONS["Application Health"] = "💠"

# IMPORTANT: main() dispatches through ROUTES, so update ROUTES as well.
ROUTES.update(EXTRA_PAGE_FUNCTIONS)
ROUTES["Application Health"] = page_application_health

# Keep the original icon mapping synchronized with the extended sidebar.
ICONS.update(PAGE_ICONS)


# =============================================================================
# 44. FINAL APPLICATION EXECUTION
# =============================================================================

# =============================================================================
# 45. ADVANCED SENSOR TREND INSPECTION
# =============================================================================

def calculate_trend_direction(dataframe, metric, recent_count=12):
    """Describe whether a metric is rising, falling or broadly stable."""
    if dataframe is None or dataframe.empty or metric not in dataframe.columns:
        return "Unavailable", 0.0
    values = pd.to_numeric(dataframe[metric], errors="coerce").dropna()
    if len(values) < 4:
        return "Insufficient data", 0.0
    recent = values.tail(max(4, integer(recent_count, 12)))
    midpoint = max(2, len(recent) // 2)
    first_mean = recent.iloc[:midpoint].mean()
    second_mean = recent.iloc[midpoint:].mean()
    difference = float(second_mean - first_mean)
    tolerance = max(abs(float(recent.mean())) * 0.02, 0.1)
    if difference > tolerance:
        return "Rising", difference
    if difference < -tolerance:
        return "Falling", difference
    return "Stable", difference


def trend_inspection_table(dataframe):
    """Build trend summaries for all supported environmental metrics."""
    rows = []
    for metric in ["temperature", "humidity", "pm25", "pm10", "co2", "pressure"]:
        if metric not in dataframe.columns:
            continue
        direction, change = calculate_trend_direction(dataframe, metric)
        rows.append({
            "Metric": metric.upper(),
            "Direction": direction,
            "Recent Change": round(change, 3),
        })
    return pd.DataFrame(rows)


def page_trend_inspection():
    """Render a dedicated trend-inspection page."""
    page_header(
        "Trend Inspection",
        "Inspect recent direction of change across sensor metrics.",
        "📈",
    )
    df = history_df()
    if df.empty:
        st.info("No historical readings are available.")
        return
    st.dataframe(
        trend_inspection_table(df),
        use_container_width=True,
        hide_index=True,
    )
    metric_options = [
        item for item in ["temperature", "humidity", "pm25", "pm10", "co2"]
        if item in df.columns
    ]
    if metric_options:
        metric = st.selectbox("Metric detail", metric_options)
        trend, change = calculate_trend_direction(df, metric)
        st.metric("Recent Direction", trend, delta=f"{change:.2f}")
        rolled = rolling_metric_statistics(df, metric, 8)
        chart_line(rolled, metric, f"{metric.upper()} with Rolling Context")


# =============================================================================
# 46. DEVICE BATTERY AND MAINTENANCE
# =============================================================================

def devices_needing_attention():
    """Return devices with warning status or low battery."""
    result = []
    for device in st.session_state.devices:
        if (
            device.get("status") != "ONLINE"
            or integer(device.get("battery", 0)) <= 30
        ):
            result.append(device)
    return result


def maintenance_recommendation(device):
    """Generate a maintenance note from device status and battery."""
    status = device.get("status", "UNKNOWN")
    battery = integer(device.get("battery", 0))
    recommendations = []
    if status == "OFFLINE":
        recommendations.append("Check power, connectivity and device availability.")
    elif status == "WARNING":
        recommendations.append("Inspect device status and recent sensor readings.")
    if battery <= 15:
        recommendations.append("Replace or recharge the battery immediately.")
    elif battery <= 30:
        recommendations.append("Plan a battery recharge or replacement.")
    if not recommendations:
        recommendations.append("No maintenance action is currently indicated.")
    return recommendations


def page_maintenance():
    """Display device maintenance and battery overview."""
    page_header(
        "Device Maintenance",
        "Review device availability and battery condition.",
        "🛠️",
    )
    devices = st.session_state.devices
    if not devices:
        st.info("No devices are registered.")
        return
    rows = []
    for device in devices:
        rows.append({
            "Device": device["name"],
            "Status": device["status"],
            "Battery (%)": integer(device.get("battery")),
            "Battery Condition": battery_category(device.get("battery")),
            "Health": sensor_health_label(device),
            "Last Seen": timestamp_text(device.get("last_seen")),
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    section("Devices Needing Attention")
    attention = devices_needing_attention()
    if not attention:
        st.success("No device maintenance warnings.")
    for device in attention:
        with st.container(border=True):
            st.markdown(f"**{device['name']}**")
            for recommendation in maintenance_recommendation(device):
                st.write(f"- {recommendation}")


# =============================================================================
# 47. SENSOR READING DETAIL VIEW
# =============================================================================

def reading_by_identifier(reading_id):
    """Find a stored reading by reading identifier."""
    df = history_df()
    if df.empty or "reading_id" not in df.columns:
        return None
    matches = df[df["reading_id"] == reading_id]
    if matches.empty:
        return None
    return matches.iloc[-1].to_dict()


def page_reading_detail():
    """Allow a user to inspect a stored sensor record."""
    page_header(
        "Reading Detail",
        "Inspect an individual sensor record and its derived indicators.",
        "🔎",
    )
    df = history_df()
    if df.empty:
        st.info("No sensor records are available.")
        return
    if "reading_id" not in df.columns:
        st.warning("Reading identifiers are not available in this dataset.")
        return
    identifiers = df["reading_id"].dropna().astype(str).tolist()
    selected = st.selectbox("Select reading", identifiers[::-1])
    record = reading_by_identifier(selected)
    if not record:
        st.error("The selected reading could not be found.")
        return
    st.json({
        key: str(value) if isinstance(value, (datetime, pd.Timestamp)) else value
        for key, value in record.items()
    })
    snapshot = create_environment_snapshot(record)
    st.dataframe(
        pd.DataFrame([
            {"Indicator": key.replace("_", " ").title(), "Value": value}
            for key, value in snapshot.items()
        ]),
        use_container_width=True,
        hide_index=True,
    )


# =============================================================================
# 48. EXTENDED APPLICATION NAVIGATION
# =============================================================================

MORE_PAGES = [
    "Trend Inspection",
    "Device Maintenance",
    "Reading Detail",
]

MORE_PAGE_FUNCTIONS = {
    "Trend Inspection": page_trend_inspection,
    "Device Maintenance": page_maintenance,
    "Reading Detail": page_reading_detail,
}

MORE_PAGE_ICONS = {
    "Trend Inspection": "📈",
    "Device Maintenance": "🛠️",
    "Reading Detail": "🔎",
}

PAGE_FUNCTIONS.update(MORE_PAGE_FUNCTIONS)
PAGES.extend(MORE_PAGES)
PAGE_ICONS.update(MORE_PAGE_ICONS)
ROUTES.update(MORE_PAGE_FUNCTIONS)
ICONS.update(MORE_PAGE_ICONS)


# =============================================================================
# 49. FINAL NAVIGATION ROUTE OVERRIDE
# =============================================================================

def render_sidebar():
    """Render all application pages with the animated Air Humid Pro brand."""
    all_pages = list(dict.fromkeys(PAGES))
    with st.sidebar:
        st.markdown(
            f'''<div class="ahp-brand">{logo_markup(58)}<div>
            <div class="ahp-brand-name">AIR HUMID PRO</div>
            <div class="ahp-brand-tag">SMART ENVIRONMENTAL MONITORING</div>
            </div></div>''',
            unsafe_allow_html=True,
        )
        st.markdown("### Navigation")
        current = st.session_state.selected_page
        index = all_pages.index(current) if current in all_pages else 0
        selected = st.radio(
            "Open page",
            all_pages,
            index=index,
            format_func=lambda name: f"{PAGE_ICONS.get(name, ICONS.get(name, '•'))}  {name}",
            key="complete_navigation",
            label_visibility="collapsed",
        )
        st.session_state.selected_page = selected
        st.divider()
        summary = device_inventory_summary()
        st.markdown("#### System Status")
        st.markdown(f'<span class="ahp-live-dot"></span><span style="font-size:.85rem">Online devices: {summary["online"]}/{summary["total"]}</span>', unsafe_allow_html=True)
        st.caption(f"🔔 Unread notifications: {len(unread_notifications())}")
        st.caption(f"📊 Data source: {st.session_state.data_source}")
        st.divider()
        st.caption(f"{APP_NAME} v{APP_VERSION}")


# =============================================================================
# 50. FINAL APPLICATION ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    main()
