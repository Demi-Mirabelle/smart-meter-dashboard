"""Find unusual readings in the smart-meter data."""
import sqlite3
import pandas as pd

DB_PATH = "data/energy.db"


def load_readings(db_path: str = DB_PATH) -> pd.DataFrame:
    """Read all readings joined with meter info from SQLite."""
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(
        """
        SELECT r.meter_id, r.timestamp, r.kwh, m.neighbourhood, m.type
        FROM readings r
        JOIN meters m ON m.meter_id = r.meter_id
        """,
        conn,
        parse_dates=["timestamp"],
    )
    conn.close()
    return df


def detect_anomalies(readings: pd.DataFrame, z_threshold: float = 4.0) -> pd.DataFrame:
    """
    Flag two kinds of anomalies:
      - 'outage': the reading is exactly 0 kWh (the meter reported no power)
      - 'spike' : the reading is far above what this meter normally uses at
                  this hour of the day (z-score above z_threshold)

    z-score = (reading - mean) / standard deviation, calculated separately for
    each meter AND each hour, so a normal evening peak is not flagged.
    """
    df = readings.copy()
    df["hour"] = df["timestamp"].dt.hour

    grouped = df.groupby(["meter_id", "hour"])["kwh"]
    mean = grouped.transform("mean")
    std = grouped.transform("std").replace(0, pd.NA)
    df["z_score"] = ((df["kwh"] - mean) / std).astype(float)

    df["anomaly_type"] = None
    df.loc[df["z_score"] > z_threshold, "anomaly_type"] = "spike"
    df.loc[df["kwh"] == 0, "anomaly_type"] = "outage"   # outage wins if both

    flagged = df[df["anomaly_type"].notna()]
    return flagged.drop(columns=["hour"]).sort_values(["meter_id", "timestamp"]).reset_index(drop=True)


if __name__ == "__main__":
    result = detect_anomalies(load_readings())
    print(result["anomaly_type"].value_counts())
    print(result.head(10))