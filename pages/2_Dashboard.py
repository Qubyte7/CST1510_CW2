"""
Terra Pulse: interactive earthquake map, KPIs, and charts.
"""

import plotly.express as px
import streamlit as st

from app_model.analyzer import EarthquakeAnalyzer
from app_model.db import connect_database
from app_model.records import ensure_records_table, get_all_records
from app_model.session import require_login
from app_model.theme import apply_theme

st.set_page_config(
    page_title="Terra Pulse",
    layout="wide",
    page_icon="static/images/favicon.ico",
)
require_login()     # Check login first so session state is ready
apply_theme()       # Apply the shared theme and sidebar brand

st.title("Earthquake Overview")

# Load earthquake data safely
conn = connect_database()
ensure_records_table(conn)
df = get_all_records(conn)
conn.close()

# Use the EarthquakeAnalyzer class to clean dates and coordinates once
analyzer = EarthquakeAnalyzer(df)
if analyzer.df.empty:
    st.warning("No valid earthquake records found.")
    st.stop()

# Sidebar filters for time range and minimum magnitude
st.sidebar.subheader("Filters")

min_date = analyzer.df["datetime"].min().date()
max_date = analyzer.df["datetime"].max().date()
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

min_mag = st.sidebar.slider(
    "Minimum magnitude",
    min_value=float(analyzer.df["mag"].min()),
    max_value=float(analyzer.df["mag"].max()),
    value=float(analyzer.df["mag"].min()),
    step=0.1,
)

# Filter using the class method
filtered = analyzer.filter_data(min_mag=min_mag, date_range=date_range)
if filtered.empty:
    st.warning("No earthquakes match these filters.")
    st.stop()

# Compute KPIs using the class method
kpis = analyzer.get_kpis(filtered)

c1, c2, c3, c4 = st.columns(4)
with c1:
    with st.container(border=True):
        st.metric("Total Earthquakes", kpis["total"])
with c2:
    with st.container(border=True):
        st.metric("Max Magnitude", kpis["max_mag"])
with c3:
    with st.container(border=True):
        st.metric("Tsunami Alerts", kpis["tsunami_count"])
with c4:
    with st.container(border=True):
        st.metric("Avg Depth (km)", kpis["avg_depth"])

# Match Plotly theme to the global is_dark toggle
plotly_template = "plotly_dark" if st.session_state.get("is_dark", True) else "plotly_white"

# Interactive Earthquake Map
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
    st.plotly_chart(fig_map, use_container_width=True, theme=None)

# Supporting Charts: Timeline and Magnitude Distribution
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
        st.plotly_chart(fig_time, use_container_width=True, theme=None)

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
        st.plotly_chart(fig_hist, use_container_width=True, theme=None)