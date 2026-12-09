# Smart Meter Dashboard

A Python dashboard that stores smart-meter readings in SQL, flags unusual usage, and visualizes demand.

## Problem
Utilities collect hourly readings from thousands of smart meters. Staff need a quick way to see
usage patterns and spot meters that spike or lose power.

## Data
Readings are simulated (50 meters, hourly, 30 days) and driven by real hourly Surrey, BC
temperatures from the free Open-Meteo API. They are not real customer data.

## Technologies
Python 3.13, pandas, NumPy, SQLite and SQL, Streamlit, Plotly, pytest, Git.

## What I built
- Data generator with daily demand patterns and a heating effect when it is cold
- SQLite database and SQL queries (daily totals, peak hours, top consumers, neighbourhood averages)
- Anomaly detector (z-score per meter and hour, plus outage detection) with unit tests
- Interactive Streamlit dashboard with filters and per-meter charts

## Results
Found 5 spikes and 20 outages across 36,000 readings. Tests pass (3/3).

## Screenshots
![Overview](docs/overview1.png)
![Overview Cont'd](docs/overview2.png)
![Meter](docs/meter.png)
![Anomalies](docs/anomalies.png)

## Run it
    pip install -r requirements.txt
    python src/generate_data.py
    python src/load_db.py
    streamlit run app.py

## Next steps
7-day demand forecast from the Surrey weather forecast; calibrate the simulation with public aggregate data.