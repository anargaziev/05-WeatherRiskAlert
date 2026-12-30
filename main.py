import csv
from datetime import datetime
from time import sleep

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

url = "https://api.open-meteo.com/v1/forecast"

cities = {
    "Quba": (41.36, 48.51),
    "Baku": (40.41, 49.87),
    "Ganja": (40.68, 46.36),
    "Shaki": (41.19, 47.17),
    "Shamakhi": (40.63, 48.64),
    "Lankaran": (38.75, 48.85)
}


@st.cache_data(ttl=1800)
def load_forecast(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,precipitation,wind_speed_10m",
        "forecast_days": 2,
        "timezone": "auto"
    }

    for attempt in range(3):
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            if attempt == 2:
                raise
            sleep(2)


st.title("Weather Risk Alert")
city = st.selectbox("City", list(cities))
latitude, longitude = cities[city]

try:
    data = load_forecast(latitude, longitude)
except requests.RequestException:
    st.error("Could not reach the weather service. Please refresh the page.")
    st.stop()

hourly = data["hourly"]
times = hourly["time"]
temperatures = hourly["temperature_2m"]
rains = hourly["precipitation"]
winds = hourly["wind_speed_10m"]


def frost_risk(temperature):
    if temperature <= 0:
        return "HIGH"
    elif temperature <= 2:
        return "MEDIUM"
    else:
        return "LOW"


def high_value_risk(value, medium_limit, high_limit):
    if value >= high_limit:
        return "HIGH"
    elif value >= medium_limit:
        return "MEDIUM"
    else:
        return "LOW"


def highest_risk(risks):
    if "HIGH" in risks:
        return "🔴 HIGH"
    elif "MEDIUM" in risks:
        return "🟠 MEDIUM"
    else:
        return "🟢 LOW"


now = datetime.now().strftime("%Y-%m-%dT%H:00")
rows = []
alerts = []

for time, temperature, rain, wind in zip(times, temperatures, rains, winds):
    if time < now:
        continue

    frost = frost_risk(temperature)
    rain_risk = high_value_risk(rain, 2, 7)
    wind_risk = high_value_risk(wind, 30, 50)

    row = [time, temperature, rain, wind, frost, rain_risk, wind_risk]
    rows.append(row)

    if frost != "LOW" or rain_risk != "LOW" or wind_risk != "LOW":
        alerts.append(row)

columns = ["time", "temperature", "rain", "wind",
           "frost_risk", "rain_risk", "wind_risk"]

with open("weather_report.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(columns)
    writer.writerows(rows)

# Dashboard
df = pd.DataFrame(rows, columns=columns)

st.write("Hours checked:", len(rows))

if len(alerts) == 0:
    st.success("No risk expected")
else:
    st.warning(f"Risky hours: {len(alerts)}")

frost_card, rain_card, wind_card = st.columns(3)

with frost_card.container(border=True):
    st.metric("Frost risk", highest_risk(list(df["frost_risk"])))
    st.caption(f"Lowest: {df['temperature'].min()} °C")

with rain_card.container(border=True):
    st.metric("Rain risk", highest_risk(list(df["rain_risk"])))
    st.caption(f"Highest: {df['rain'].max()} mm")

with wind_card.container(border=True):
    st.metric("Wind risk", highest_risk(list(df["wind_risk"])))
    st.caption(f"Highest: {df['wind'].max()} km/h")

st.subheader("Temperature (°C)")
temperature_chart = px.line(df, x="time", y="temperature")
temperature_chart.add_hline(y=2, line_dash="dash", line_color="orange",
                            annotation_text="MEDIUM")
temperature_chart.add_hline(y=0, line_dash="dash", line_color="red",
                            annotation_text="HIGH")
st.plotly_chart(temperature_chart)

st.subheader("Rain (mm)")
rain_chart = px.bar(df, x="time", y="rain")
rain_chart.add_hline(y=2, line_dash="dash", line_color="orange",
                     annotation_text="MEDIUM")
rain_chart.add_hline(y=7, line_dash="dash", line_color="red",
                     annotation_text="HIGH")
st.plotly_chart(rain_chart)

st.subheader("Wind (km/h)")
wind_chart = px.line(df, x="time", y="wind")
wind_chart.add_hline(y=30, line_dash="dash", line_color="orange",
                     annotation_text="MEDIUM")
wind_chart.add_hline(y=50, line_dash="dash", line_color="red",
                     annotation_text="HIGH")
st.plotly_chart(wind_chart)

st.subheader("Hourly report")
st.dataframe(df)