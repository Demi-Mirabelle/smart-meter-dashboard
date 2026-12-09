"""Load the CSV files into a SQLite database (data/energy.db)."""
import sqlite3
import pandas as pd

conn = sqlite3.connect("data/energy.db")

meters = pd.read_csv("data/meters.csv")
readings = pd.read_csv("data/readings.csv")
weather = pd.read_csv("data/weather.csv")

# if_exists="replace" lets you re-run the script safely
meters.to_sql("meters", conn, if_exists="replace", index=False)
readings.to_sql("readings", conn, if_exists="replace", index=False)
weather.to_sql("weather", conn, if_exists="replace", index=False)

conn.execute("CREATE INDEX IF NOT EXISTS idx_readings_meter ON readings(meter_id)")
conn.commit()

for table in ["meters", "readings", "weather"]:
    n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {n:,} rows")
conn.close()
