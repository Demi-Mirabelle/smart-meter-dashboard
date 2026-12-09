import pandas as pd
from src.anomalies import detect_anomalies


def make_readings(values):
    """Build readings for one meter: one reading per day, all at 7pm."""
    times = pd.date_range("2026-11-01 19:00", periods=len(values), freq="D")
    return pd.DataFrame({"meter_id": 1, "timestamp": times, "kwh": values})


def test_spike_is_flagged():
    values = [1.0, 1.1, 0.9, 1.0, 1.05, 0.95] * 5 + [9.0]   # 31 days, last one is a spike
    result = detect_anomalies(make_readings(values))
    assert len(result) == 1
    assert result.iloc[0]["anomaly_type"] == "spike"
    assert result.iloc[0]["kwh"] == 9.0


def test_outage_is_flagged():
    values = [1.0, 1.1, 0.9, 0.0, 1.05, 0.95, 1.0, 1.1, 0.9, 1.0]
    result = detect_anomalies(make_readings(values))
    assert "outage" in result["anomaly_type"].values


def test_normal_data_has_no_anomalies():
    values = [1.0, 1.1, 0.9, 1.0, 1.05, 0.95, 1.0, 1.1, 0.9, 1.0]
    result = detect_anomalies(make_readings(values))
    assert result.empty
    