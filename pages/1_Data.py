"""
Terra Pulse: search, sort, and export earthquake records.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login
from app_model.theme import apply_theme

st.set_page_config(page_title="Terra Pulse", layout="wide", page_icon= "./static/images/favicon.ico")
apply_theme()       # consistent dark/light theme + rounded cards
require_login()     # protect page (and keep URL token on refresh)

st.title("Data Explorer")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

# Card 1: Search & Sort controls
with st.container(border=True):
    c1, c2, c3, c4 = st.columns([2, 3, 2, 1.5])
    search_column = c1.selectbox("Search in column", get_columns(conn))
    search_text = c2.text_input("Contains", live=True, placeholder="Type to filter...")

    if search_text:
        df = search_records(conn, search_column, search_text)

    # Convert Unix milliseconds to readable datetime after querying
    if "time" in df.columns:
        df["time"] = pd.to_datetime(df["time"], unit="ms")

    sort_column = c3.selectbox("Sort by", df.columns)
    largest_first = c4.checkbox("Largest first", value=True)
    df = df.sort_values(sort_column, ascending=not largest_first)

total_rows = count_records(conn)
conn.close()

# Card 2: Table + Download button
with st.container(border=True):
    top_left, top_right = st.columns([3, 1])
    top_left.caption(f"Showing **{len(df)}** of **{total_rows}** rows")
    top_right.download_button(
        label="Download CSV",
        data=df.to_csv(index=False),
        file_name="terra_pulse_filtered.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.dataframe(df, use_container_width=True, hide_index=True)