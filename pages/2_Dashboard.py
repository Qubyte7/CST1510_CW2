"""
Terra Pulse: interactive earthquake map, KPIs, and charts.
"""

import ast
import pandas as pd
import plotly.express as px
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.theme import apply_theme

st.set_page_config(page_title="Terra Pulse", layout="wide", page_icon= "./static/images/favicon.ico")
apply_theme()       # applying theme
require_login()     # protect page

st.title("Earthquake Overview")

# getting earthquake data
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# Prepare time and coordinates for mapping
# we turn milliseconds time into appropriate date time
df["datetime"] = pd.to_datetime(df["time"], unit="ms")


def parse_coords(coord_str):
    """Turn '[lon, lat, depth]' string into (lon, lat, depth)."""
    try:
        coords = ast.literal_eval(str(coord_str))
        return pd.Series([coords[0], coords[1], coords[2]])
    except Exception:
        return pd.Series([None, None, None])


df[["lon", "lat", "depth"]] = df["geometry_coordinates"].apply(parse_coords)
df = df.dropna(subset=["lat", "lon", "mag"]).copy()

# Sidebar filters the time range and minimum magnitude)
st.sidebar.subheader("Filters")

min_date = df["datetime"].min().date()
max_date = df["datetime"].max().date()
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

min_mag = st.sidebar.slider(
    "Minimum magnitude",
    min_value=float(df["mag"].min()),
    max_value=float(df["mag"].max()),
    value=float(df["mag"].min()),
    step=0.1,
)

# Apply filters safely (handles the brief moment while picking a 2-date range)
filtered = df[df["mag"] >= min_mag]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_d, end_d = date_range
    filtered = filtered[
        (filtered["datetime"].dt.date >= start_d)
        & (filtered["datetime"].dt.date <= end_d)
    ]

if filtered.empty:
    st.warning("No earthquakes match these filters.")
    st.stop()

# KPI Cards
c1, c2, c3, c4 = st.columns(4)
with c1:
    with st.container(border=True):
        st.metric("Total Earthquakes", len(filtered))
with c2:
    with st.container(border=True):
        st.metric("Max Magnitude", round(filtered["mag"].max(), 1))
with c3:
    with st.container(border=True):
        tsunami_count = int((filtered["tsunami"] == 1).sum())
        st.metric("Tsunami Alerts", tsunami_count)
with c4:
    with st.container(border=True):
        st.metric("Avg Depth (km)", round(filtered["depth"].mean(), 1))

# styling our ploty_template for our map
plotly_template = "plotly_dark" if st.session_state.get("dark_mode", True) else "plotly_white"

# 5. Interactive Earthquake Map
with st.container(border=True):
    st.subheader("Global Earthquake Map")
    fig_map = px.scatter_geo(
        filtered,
        lat="lat",
        lon="lon",
        size="mag",
        color="mag",
        color_continuous_scale="YlOrRd",
        hover_name="location",
        hover_data={"mag": True, "depth": ":.1f", "datetime": True, "lat": False, "lon": False},
        projection="natural earth",
        template=plotly_template,
    )
    fig_map.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        geo=dict(bgcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig_map, use_container_width=True,theme=None)

# 6. Supporting Charts (Timeline + Magnitude Distribution)
left, right = st.columns(2)

with left:
    with st.container(border=True):
        st.subheader("Earthquakes Over Time")
        daily = filtered.groupby(filtered["datetime"].dt.date).size().reset_index(name="count")
        fig_time = px.bar(
            daily,
            x="datetime",
            y="count",
            color_discrete_sequence=["#7C5CFF"],
            template=plotly_template,
        )
        fig_time.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_time, use_container_width=True)

with right:
    with st.container(border=True):
        st.subheader("Magnitude Distribution")
        fig_hist = px.histogram(
            filtered,
            x="mag",
            nbins=20,
            color_discrete_sequence=["#7C5CFF"],
            template=plotly_template,
        )
        fig_hist.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_hist, use_container_width=True)