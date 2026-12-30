# Weather Risk Alert

A Python dashboard that turns live weather forecasts into frost, rain and wind risk alerts for farms.

## Features
- Fetches hourly forecast data from the Open-Meteo API
- City selector with six locations in Azerbaijan
- Rates frost, rain and wind risk as LOW, MEDIUM or HIGH
- Shows a risk card for each hazard
- Interactive charts with the risk limits marked
- Retries automatically if the connection drops
- Saves the hourly report to a CSV file

## How to run
    pip install -r requirements.txt
    streamlit run main.py

## Risk levels
| Risk | MEDIUM | HIGH |
|---|---|---|
| Frost | 2 °C or below | 0 °C or below |
| Rain (hourly) | 2 mm or more | 7 mm or more |
| Wind | 30 km/h or more | 50 km/h or more |

These are starting values, not expert agricultural advice.

## Technologies
Python, Streamlit, Plotly, Pandas, requests, REST API

## Data source
Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0)