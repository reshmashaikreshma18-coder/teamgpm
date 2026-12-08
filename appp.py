import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from streamlit_geolocation import streamlit_geolocation
from datetime import timedelta


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="AirWatch | Air Intelligence",
    page_icon="🌍",
    layout="wide"
)


# ==================================================
# PREMIUM WHITE + BLUE + VIOLET THEME
# ==================================================

st.markdown("""
<style>
.stApp {
    background: #F5F7FF;
    color: #202B45;
}

.block-container {
    max-width: 1450px;
    padding: 1.5rem 2rem 3rem 2rem;
}

.hero {
    background: linear-gradient(120deg, #2448B8, #6042B8);
    padding: 34px;
    border-radius: 20px;
    margin-bottom: 28px;
    box-shadow: 0 8px 25px rgba(49,87,213,0.16);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 40px !important;
    font-weight: 800 !important;
    margin: 0;
}

.hero p {
    color: #F0F2FF !important;
    font-size: 14px;
    letter-spacing: 1px;
    margin-bottom: 0;
}

h1, h2, h3 {
    color: #172554 !important;
    font-weight: 800 !important;
}

p, label {
    color: #475569;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DCE4F2;
    border-radius: 15px;
    padding: 19px;
    box-shadow: 0 5px 18px rgba(32,43,69,0.05);
}

div[data-testid="stMetricLabel"] {
    color: #64748B !important;
}

div[data-testid="stMetricValue"] {
    color: #2448B8 !important;
    font-weight: 800;
}

.stButton > button {
    background: #2448B8;
    color: #FFFFFF !important;
    border: none;
    border-radius: 10px;
    font-weight: 650;
}

.stButton > button:hover {
    background: #1D3690;
    color: #FFFFFF !important;
}

/* Dark navy download button */
.stDownloadButton > button {
    background: #172554 !important;
    color: #FFFFFF !important;
    border: 1px solid #172554 !important;
    border-radius: 10px;
    font-weight: 700;
}

.stDownloadButton > button:hover {
    background: #263B78 !important;
    color: #FFFFFF !important;
    border-color: #263B78 !important;
}

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #DCE4F2;
    border-radius: 12px;
}

.stTextInput input {
    background: #FFFFFF;
    color: #202B45;
    border: 1px solid #CBD5E1;
    border-radius: 9px;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border-color: #DCE4F2;
}

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 22px;
}

.forecast-heading {
    color: #172554;
    font-size: 30px;
    font-weight: 800;
    margin: 0 0 6px 0;
}

.forecast-subheading {
    color: #475569;
    font-size: 15px;
    margin: 0 0 18px 0;
}

.forecast-card {
    background: #FFFFFF;
    border: 1px solid #DCE4F2;
    border-radius: 16px;
    padding: 12px 14px 4px 14px;
    box-shadow: 0 5px 18px rgba(32,43,69,0.05);
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# AQI CLASSIFICATION
# ==================================================

def get_aqi_status(aqi):
    if aqi is None or pd.isna(aqi):
        return "Unavailable", "AQI data unavailable."

    if aqi <= 50:
        return "Good", "Air quality is satisfactory."
    elif aqi <= 100:
        return "Moderate", "Unusually sensitive people may experience effects."
    elif aqi <= 150:
        return (
            "Unhealthy for Sensitive Groups",
            "Sensitive groups should reduce prolonged outdoor exertion."
        )
    elif aqi <= 200:
        return "Unhealthy", "Consider reducing prolonged outdoor exertion."
    elif aqi <= 300:
        return "Very Unhealthy", "Avoid prolonged outdoor exertion."

    return (
        "Hazardous",
        "Follow official health guidance and reduce outdoor exposure."
    )


# ==================================================
# HEALTH ADVISORY
# ==================================================

def get_advice(aqi):
    if aqi is None or pd.isna(aqi):
        return "Health advisory unavailable."

    if aqi <= 50:
        return "Normal outdoor activities can continue."
    elif aqi <= 100:
        return "Sensitive people should monitor symptoms."
    elif aqi <= 150:
        return "Children and sensitive groups should limit prolonged outdoor activity."
    elif aqi <= 200:
        return "Consider reducing prolonged outdoor activity."

    return "Reduce outdoor exposure and follow official local health advisories."


# ==================================================
# HEADER
# ==================================================

st.markdown("""
<div class="hero">
    <h1>🌍 AirWatch</h1>
    <p>URBAN AIR QUALITY INTELLIGENCE & FORECASTING PLATFORM</p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# LOCATION DETECTION
# ==================================================

st.markdown("## 📍 Detect Your Location")

st.write(
    "Allow browser location permission to analyse air quality "
    "for your current geographical location."
)

location = streamlit_geolocation()

latitude = None
longitude = None

if isinstance(location, dict):
    latitude = location.get("latitude")
    longitude = location.get("longitude")


# ==================================================
# MANUAL COORDINATES
# ==================================================

with st.expander("Enter coordinates manually"):
    manual_lat = st.text_input(
        "Latitude",
        placeholder="Example: 15.8000"
    )

    manual_lon = st.text_input(
        "Longitude",
        placeholder="Example: 78.1000"
    )

    if manual_lat.strip() and manual_lon.strip():
        try:
            test_lat = float(manual_lat)
            test_lon = float(manual_lon)

            if -90 <= test_lat <= 90 and -180 <= test_lon <= 180:
                latitude = test_lat
                longitude = test_lon
            else:
                st.error("Enter valid coordinates.")

        except ValueError:
            st.error("Coordinates must be numbers.")


if latitude is None or longitude is None:
    st.info(
        "Location not detected. Allow browser permission "
        "or enter coordinates manually."
    )
    st.stop()


# ==================================================
# INTERACTIVE MAP
# ==================================================

st.markdown("## 🗺️ Your Location on Map")

map_figure = go.Figure()

map_figure.add_trace(
    go.Scattermap(
        lat=[latitude],
        lon=[longitude],
        mode="markers+text",
        text=["YOU"],
        textposition="top center",
        textfont=dict(
            size=15,
            color="#2448B8"
        ),
        marker=dict(
            size=18,
            color="#6042B8"
        ),
        hovertemplate=(
            "<b>Your Selected Location</b><br>"
            "Latitude: %{lat:.5f}<br>"
            "Longitude: %{lon:.5f}"
            "<extra></extra>"
        )
    )
)

map_figure.update_layout(
    map=dict(
        style="open-street-map",
        center=dict(
            lat=latitude,
            lon=longitude
        ),
        zoom=13
    ),
    height=430,
    margin=dict(l=0, r=0, t=0, b=0),
    paper_bgcolor="#FFFFFF",
    font=dict(
        family="Arial",
        color="#172554"
    )
)

st.plotly_chart(
    map_figure,
    use_container_width=True,
    config={
        "scrollZoom": True,
        "displayModeBar": True
    }
)


# ==================================================
# AIR QUALITY API
# ==================================================

@st.cache_data(ttl=900)
def get_air_quality(latitude, longitude):
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "us_aqi,pm2_5,pm10,nitrogen_dioxide,"
            "sulphur_dioxide,ozone,carbon_monoxide"
        ),
        "hourly": (
            "us_aqi,pm2_5,pm10,nitrogen_dioxide,"
            "sulphur_dioxide,ozone,carbon_monoxide"
        ),
        "forecast_hours": 72,
        "timezone": "auto"
    }

    response = requests.get(
        url,
        params=params,
        timeout=25
    )

    response.raise_for_status()
    data = response.json()

    if "current" not in data or "hourly" not in data:
        raise ValueError("Air-quality information was not returned.")

    return data


# ==================================================
# FETCH DATA
# ==================================================

try:
    with st.spinner("Analysing air quality..."):
        air_data = get_air_quality(latitude, longitude)

except Exception as error:
    st.error("Unable to retrieve air-quality information.")
    st.caption(f"Technical details: {error}")
    st.stop()


current = air_data["current"]
hourly = air_data["hourly"]


# ==================================================
# CURRENT AIR QUALITY
# ==================================================

st.markdown("## 🌫️ Current Air Quality")

aqi = current.get("us_aqi")
status, description = get_aqi_status(aqi)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "US Air Quality Index",
        round(aqi) if aqi is not None else "N/A",
        status
    )

with col2:
    pm25 = current.get("pm2_5")
    st.metric(
        "PM2.5",
        f"{pm25:.2f} µg/m³" if pm25 is not None else "N/A"
    )

with col3:
    pm10 = current.get("pm10")
    st.metric(
        "PM10",
        f"{pm10:.2f} µg/m³" if pm10 is not None else "N/A"
    )

st.info(f"**{status}:** {description}")


# ==================================================
# POLLUTANT ANALYSIS
# ==================================================

st.markdown("## 🧪 Pollutant Analysis")

pollutants = [
    ("PM2.5", "pm2_5", "µg/m³"),
    ("PM10", "pm10", "µg/m³"),
    ("Nitrogen Dioxide", "nitrogen_dioxide", "µg/m³"),
    ("Sulphur Dioxide", "sulphur_dioxide", "µg/m³"),
    ("Ozone", "ozone", "µg/m³"),
    ("Carbon Monoxide", "carbon_monoxide", "µg/m³")
]

pollutant_columns = st.columns(3)

for index, (label, key, unit) in enumerate(pollutants):
    value = current.get(key)

    with pollutant_columns[index % 3]:
        if value is not None:
            st.metric(label, f"{value:.2f} {unit}")
        else:
            st.metric(label, "Unavailable")


# ==================================================
# FORECAST PREPARATION
# ==================================================

forecast_df = pd.DataFrame(hourly)

forecast_df["time"] = pd.to_datetime(
    forecast_df["time"],
    errors="coerce"
)

forecast_df = forecast_df.rename(columns={
    "time": "Time",
    "us_aqi": "US AQI",
    "pm2_5": "PM2.5",
    "pm10": "PM10",
    "nitrogen_dioxide": "NO2",
    "sulphur_dioxide": "SO2",
    "ozone": "Ozone",
    "carbon_monoxide": "CO"
})

forecast_df = forecast_df.dropna(
    subset=["Time", "US AQI"]
)

forecast_df = forecast_df.sort_values("Time")

now = pd.Timestamp.now().floor("h")

forecast_df = forecast_df[
    forecast_df["Time"] >= now
].head(72)


# ==================================================
# 72-HOUR FORECAST
# ==================================================

st.markdown("""
<div class="forecast-heading">
    📈 Air Quality Forecast
</div>
<div class="forecast-subheading">
    Hourly US AQI forecast for the next 72 hours
</div>
""", unsafe_allow_html=True)

if forecast_df.empty:
    st.warning("Forecast data is unavailable.")

else:
    chart = px.line(
        forecast_df,
        x="Time",
        y="US AQI",
        markers=True,
        labels={
            "US AQI": "US Air Quality Index",
            "Time": "Local Time"
        }
    )

    chart.update_traces(
        line=dict(
            color="#3157D5",
            width=4
        ),
        marker=dict(
            color="#7657D5",
            size=7,
            line=dict(
                color="#FFFFFF",
                width=1.5
            )
        ),
        hovertemplate=(
            "<b>%{x|%a, %d %b %I:%M %p}</b><br>"
            "US AQI: %{y:.0f}"
            "<extra></extra>"
        )
    )

    chart.update_layout(
        title=dict(
            text="72-Hour Air Quality Forecast",
            x=0.02,
            xanchor="left",
            font=dict(
                family="Arial",
                size=23,
                color="#172554"
            )
        ),
        template="plotly_white",
        height=450,
        hovermode="x unified",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#172554",
            size=13
        ),
        margin=dict(
            l=25,
            r=25,
            t=80,
            b=25
        ),
        xaxis=dict(
            title=dict(
                text="Local Time",
                font=dict(
                    color="#334155",
                    size=14
                )
            ),
            tickfont=dict(color="#475569"),
            showgrid=False,
            linecolor="#CBD5E1"
        ),
        yaxis=dict(
            title=dict(
                text="US AQI",
                font=dict(
                    color="#334155",
                    size=14
                )
            ),
            tickfont=dict(color="#475569"),
            showgrid=True,
            gridcolor="#E2E8F0",
            zeroline=False
        )
    )

    chart.add_hline(
        y=50,
        line_dash="dash",
        line_color="#D97706",
        line_width=2,
        annotation_text="AQI 50",
        annotation_position="top left",
        annotation_font=dict(
            color="#92400E",
            size=12
        )
    )

    st.plotly_chart(
        chart,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "scrollZoom": False
        }
    )


# ==================================================
# TOMORROW FORECAST
# ==================================================

st.markdown("### 📅 Tomorrow's Forecast")

tomorrow = (now + timedelta(days=1)).date()

tomorrow_df = forecast_df[
    forecast_df["Time"].dt.date == tomorrow
]

if tomorrow_df.empty:
    st.info("Tomorrow's forecast is unavailable.")

else:
    st.dataframe(
        tomorrow_df[["Time", "US AQI", "PM2.5", "PM10"]],
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# COMPLETE FORECAST
# ==================================================

with st.expander("View all 72-hour readings"):
    st.dataframe(
        forecast_df,
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# DOWNLOAD FORECAST
# ==================================================

csv_data = forecast_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    "⬇ Download 72-Hour Forecast",
    data=csv_data,
    file_name="airwatch_forecast.csv",
    mime="text/csv"
)


# ==================================================
# HEALTH ADVISORY
# ==================================================

st.markdown("## 🩺 Health Advisory")

st.markdown(f"""
<div style="
    background:#FFFFFF;
    border:1px solid #DCE4F2;
    padding:24px;
    border-radius:15px;
    box-shadow:0 5px 18px rgba(32,43,69,0.05);
">
    <h3 style="color:#6042B8 !important;">Health Recommendation</h3>
    <p style="color:#334155;">{get_advice(aqi)}</p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# POLICY SCENARIO SIMULATOR
# ==================================================

st.markdown("## 🏙️ Policy Scenario Simulator")

st.write(
    "Explore an assumed reduction in urban transport emissions."
)

transport_reduction = st.slider(
    "Assumed transport-emission reduction (%)",
    min_value=0,
    max_value=50,
    value=10,
    step=5
)

st.metric(
    "Selected policy scenario",
    f"{transport_reduction}%"
)

st.caption(
    "Illustrative policy assumption only. "
    "This does not calculate or predict a real AQI improvement."
)


# ==================================================
# DATA SOURCES
# ==================================================

st.divider()

st.markdown("### Data Sources")

st.write("Air-quality data: Open-Meteo Air Quality API.")
st.write("Map: OpenStreetMap.")

st.caption(
    "Air-quality values are atmospheric model estimates for the "
    "selected geographical grid, not direct measurements from a "
    "sensor installed at the displayed location. AQI shown is US AQI."
)

st.markdown(
    "[Open-Meteo API](https://open-meteo.com/en/docs/air-quality-api)"
    " | "
    "[OpenStreetMap](https://www.openstreetmap.org/)"
)

st.markdown("""
<div class="footer">
    AirWatch | Urban Air Quality Intelligence | Hackathon 2026
</div>
""", unsafe_allow_html=True)