"""Smart Meter Dashboard (Streamlit). Run with:  streamlit run app.py"""
import pandas as pd
import plotly.express as px
import streamlit as st

from src.anomalies import detect_anomalies, load_readings

st.set_page_config(page_title="Smart Meter Dashboard", page_icon="⚡", layout="wide")


@st.cache_data
def get_data():
    readings = load_readings()
    anomalies = detect_anomalies(readings)
    return readings, anomalies


readings, anomalies = get_data()

st.title("⚡ Smart Meter Energy Dashboard")
st.caption("Simulated smart-meter readings for 50 homes in Surrey, BC, driven by real hourly temperatures.")

# ---- Sidebar filters ----
st.sidebar.header("Filters")
neighbourhoods = sorted(readings["neighbourhood"].unique())
chosen = st.sidebar.multiselect("Neighbourhood", neighbourhoods, default=neighbourhoods)
filtered = readings[readings["neighbourhood"].isin(chosen)]
filtered_anoms = anomalies[anomalies["neighbourhood"].isin(chosen)]

tab_overview, tab_meter, tab_anoms, tab_forecast = st.tabs(
    ["Overview", "Single meter", "Anomalies", "Forecast"]
)

# ---- Overview ----
with tab_overview:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Meters", filtered["meter_id"].nunique())
    c2.metric("Total usage (kWh)", f"{filtered['kwh'].sum():,.0f}")
    c3.metric("Avg per reading (kWh)", f"{filtered['kwh'].mean():.2f}")
    c4.metric("Anomalies found", len(filtered_anoms))

    daily = filtered.groupby(filtered["timestamp"].dt.date)["kwh"].sum().reset_index()
    daily.columns = ["day", "total_kwh"]
    st.plotly_chart(px.line(daily, x="day", y="total_kwh", title="Daily total usage (kWh)"),
                    width="stretch")

    left, right = st.columns(2)
    hourly = filtered.groupby(filtered["timestamp"].dt.hour)["kwh"].mean().reset_index()
    hourly.columns = ["hour", "avg_kwh"]
    left.plotly_chart(px.bar(hourly, x="hour", y="avg_kwh", title="Average usage by hour of day"),
                      width="stretch")

    by_n = filtered.groupby("neighbourhood")["kwh"].mean().reset_index()
    right.plotly_chart(px.bar(by_n, x="neighbourhood", y="kwh",
                              title="Average usage by neighbourhood (kWh)"),
                       width="stretch")

    top = (filtered.groupby(["meter_id", "neighbourhood", "type"])["kwh"].sum()
           .sort_values(ascending=False).head(10).reset_index())
    top.columns = ["Meter", "Neighbourhood", "Type", "Total kWh"]
    st.subheader("Top 10 consumers")
    st.dataframe(top.round(1), hide_index=True, width="stretch")

# ---- Single meter ----
with tab_meter:
    meter_id = st.selectbox("Choose a meter", sorted(filtered["meter_id"].unique()))
    one = filtered[filtered["meter_id"] == meter_id]
    fig = px.line(one, x="timestamp", y="kwh", title=f"Meter {meter_id}: hourly usage (kWh)")
    flagged = filtered_anoms[filtered_anoms["meter_id"] == meter_id]
    if not flagged.empty:
        fig.add_scatter(x=flagged["timestamp"], y=flagged["kwh"], mode="markers",
                        marker=dict(color="red", size=10), name="Anomaly")
    st.plotly_chart(fig, width="stretch")
    st.write(f"Neighbourhood: **{one['neighbourhood'].iloc[0]}**, type: **{one['type'].iloc[0]}**")

# ---- Anomalies ----
with tab_anoms:
    st.write("Spikes are readings more than 4 standard deviations above what that meter "
             "normally uses at that hour. Outages are readings of exactly 0 kWh.")
    if filtered_anoms.empty:
        st.success("No anomalies found.")
    else:
        table = filtered_anoms[["meter_id", "timestamp", "kwh", "anomaly_type", "neighbourhood"]]
        st.dataframe(table, hide_index=True, width="stretch")

# ---- Forecast (Project A plugs in here) ----
with tab_forecast:
    st.info("Coming soon: 7-day demand forecast based on the Surrey weather forecast.")
    