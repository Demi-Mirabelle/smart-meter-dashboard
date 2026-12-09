"""
Generate synthetic smart-meter data tied to REAL Surrey, BC temperatures.

- Temperatures come from the free Open-Meteo archive API (no key needed).
- Meter readings (kWh) are SIMULATED: usage rises when it is cold (heating)
  and follows a daily pattern (morning + evening peaks).
- A few spikes and outages are injected on purpose so the anomaly
  detector in a later step has something to find.
"""
import numpy as np
import pandas as pd
import requests
from datetime import date, timedelta

SEED = 42
N_METERS = 50
DAYS = 30
LAT, LON = 49.19, -122.85  # Surrey, BC
NEIGHBOURHOODS = ["Guildford", "Newton", "Fleetwood", "Cloverdale", "South Surrey"]

rng = np.random.default_rng(SEED)


def get_temperatures() -> pd.DataFrame:
    """Hourly temperatures (deg C) for the last DAYS days. Falls back to fake data if offline."""
    end = date.today() - timedelta(days=7)      # archive data lags a few days
    start = end - timedelta(days=DAYS - 1)
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": LAT, "longitude": LON,
        "start_date": start.isoformat(), "end_date": end.isoformat(),
        "hourly": "temperature_2m", "timezone": "America/Vancouver",
    }
    try:
        r = requests.get(url, params=params, timeout=20)
        r.raise_for_status()
        h = r.json()["hourly"]
        return pd.DataFrame({"timestamp": pd.to_datetime(h["time"]),
                             "temp_c": h["temperature_2m"]})
    except Exception as e:
        print(f"Weather API failed ({e}); using fake temperatures instead.")
        times = pd.date_range(start, periods=DAYS * 24, freq="h")
        temp = 5 + 4 * np.sin((times.hour - 9) / 24 * 2 * np.pi) + rng.normal(0, 1.5, len(times))
        return pd.DataFrame({"timestamp": times, "temp_c": temp})


def daily_shape(hour: np.ndarray) -> np.ndarray:
    """Relative demand by hour: morning peak ~7-8am, evening peak ~6-8pm."""
    morning = np.exp(-((hour - 7.5) ** 2) / 4)
    evening = np.exp(-((hour - 19) ** 2) / 6)
    return 0.4 + 0.6 * morning + 1.0 * evening


def main():
    weather = get_temperatures()
    hours = weather["timestamp"].dt.hour.to_numpy()
    shape = daily_shape(hours)
    # Heating effect: extra kWh for every degree below 15 C.
    heating = np.clip(15 - weather["temp_c"].to_numpy(), 0, None)

    meters = pd.DataFrame({
        "meter_id": range(1, N_METERS + 1),
        "neighbourhood": rng.choice(NEIGHBOURHOODS, N_METERS),
        "type": rng.choice(["house", "apartment"], N_METERS, p=[0.6, 0.4]),
    })

    rows = []
    for _, m in meters.iterrows():
        size = 1.0 if m["type"] == "house" else 0.5
        base = rng.uniform(0.3, 0.7) * size
        kwh = (base * shape + 0.03 * size * heating * shape
               + rng.normal(0, 0.05, len(shape)))
        kwh = np.clip(kwh, 0.01, None)
        # Inject anomalies in ~10% of meters
        if rng.random() < 0.10:
            idx = rng.integers(0, len(kwh) - 6)
            kwh[idx] *= rng.uniform(6, 10)            # spike
        if rng.random() < 0.10:
            idx = rng.integers(0, len(kwh) - 6)
            kwh[idx:idx + 4] = 0.0                    # outage
        rows.append(pd.DataFrame({
            "meter_id": m["meter_id"],
            "timestamp": weather["timestamp"],
            "kwh": kwh.round(3),
        }))

    readings = pd.concat(rows, ignore_index=True)
    meters.to_csv("data/meters.csv", index=False)
    readings.to_csv("data/readings.csv", index=False)
    weather.to_csv("data/weather.csv", index=False)
    print(f"Wrote {len(meters)} meters, {len(readings):,} readings, {len(weather)} weather rows.")


if __name__ == "__main__":
    main()