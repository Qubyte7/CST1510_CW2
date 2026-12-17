"""
pages/3_Manage.py
Add, edit, and delete earthquake records with unique ID checks and persistent tab state.
"""

import ast
import time
import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    add_record,
    delete_record,
    ensure_records_table,
    get_all_records,
    get_columns,
    update_record,
)
from app_model.session import require_login
from app_model.theme import apply_theme

st.set_page_config(
    page_title="Terra Pulse | Manage",
    page_icon="static/images/favicon.ico",
    layout="wide",
)
require_login()
apply_theme()

FIELD_INFO = {
    "id": ("Event ID", "Unique earthquake ID, for example us7000abc1"),
    "mag": ("Magnitude (0.0 to 10.0)", "Earthquake strength on the magnitude scale"),
    "time": ("Timestamp (Unix milliseconds)", "Milliseconds since 1970, for example 1712345678000"),
    "location": ("Location", "Place description, for example 10km NE of Tokyo, Japan"),
    "alert": ("PAGER Alert Level", "Official USGS alert colour or blank if none"),
    "tsunami": ("Tsunami Warning (0 = No, 1 = Yes)", "Set to 1 if a tsunami warning was issued"),
    "sig": ("Significance Score (0 to 3000)", "Overall event significance calculated by USGS"),
    "nst": ("Seismic Stations Count (nst)", "Number of seismic stations that reported the event"),
    "magtype": ("Magnitude Type", "Measurement method such as ml, mw, mb, or md"),
    "geometry_coordinates": (
        "Coordinates [lon, lat, depth_km]",
        "List of three numbers: longitude, latitude, and depth in km",
    ),
}

VALID_ALERTS = ["", "green", "yellow", "orange", "red"]


def validate_field(column, value):
    """Validate a single column value for both Add and Edit forms."""
    if column in ("id", "location", "magtype"):
        if str(value).strip() == "":
            return False, f"{FIELD_INFO.get(column, (column,))[0]} cannot be empty."

    elif column == "mag":
        if not (0.0 <= float(value) <= 10.0):
            return False, "Magnitude must be between 0.0 and 10.0."

    elif column == "time":
        if int(value) <= 0:
            return False, "Timestamp (milliseconds) must be a positive number."

    elif column == "tsunami":
        if int(value) not in (0, 1):
            return False, "Tsunami must be 0 (No) or 1 (Yes)."

    elif column == "alert":
        if str(value) not in VALID_ALERTS:
            return False, "Alert must be blank, green, yellow, orange, or red."

    elif column == "sig":
        if not (0 <= float(value) <= 3000):
            return False, "Significance score must be between 0 and 3000."

    elif column == "nst":
        if not (0 <= float(value) <= 1000):
            return False, "Seismic station count (nst) must be between 0 and 1000."

    elif column == "geometry_coordinates":
        try:
            coords = ast.literal_eval(str(value).strip())
            if not isinstance(coords, list) or len(coords) != 3:
                return False, "Coordinates must be a list of 3 numbers: [lon, lat, depth_km]."
            lon, lat, depth = float(coords[0]), float(coords[1]), float(coords[2])
            if not (-180 <= lon <= 180):
                return False, "Longitude must be between -180 and 180."
            if not (-90 <= lat <= 90):
                return False, "Latitude must be between -90 and 90."
            if not (-10 <= depth <= 750):
                return False, "Depth must be between -10 and 750 km."
        except Exception:
            return False, "Coordinates must look like [-117.5, 35.7, 8.2]."

    return True, ""


def render_field_input(container, column, is_numeric, key_prefix):
    """Draw an appropriate input widget with units and helpful defaults."""
    label, help_text = FIELD_INFO.get(column, (column, ""))
    widget_key = f"{key_prefix}_{column}"

    if column == "alert":
        return container.selectbox(label, VALID_ALERTS, help=help_text, key=widget_key)
    if column == "tsunami":
        return container.selectbox(
            label,
            [0, 1],
            format_func=lambda x: "0 (No)" if x == 0 else "1 (Yes)",
            help=help_text,
            key=widget_key,
        )
    if column == "mag":
        return container.number_input(
            label, min_value=0.0, max_value=10.0, value=4.5, step=0.1, help=help_text, key=widget_key
        )
    if column == "time":
        default_ms = int(time.time() * 1000)
        return container.number_input(
            label, min_value=1, value=default_ms, step=1000, help=help_text, key=widget_key
        )
    if column == "geometry_coordinates":
        return container.text_input(
            label, value="[-117.5, 35.7, 8.2]", help=help_text, key=widget_key
        )
    if is_numeric:
        return container.number_input(label, min_value=0.0, value=0.0, help=help_text, key=widget_key)
    return container.text_input(label, help=help_text, key=widget_key)


st.title("Terra Pulse: Manage Records")

conn = connect_database()
ensure_records_table(conn)

df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

with st.container(border=True):
    # Track the active tab in session state so reruns and Enter never reset to tab 1
    add_tab, edit_tab, delete_tab = st.tabs(
        ["Add a row", "Edit a value", "Delete a row"],
        key="manage_tabs",
        on_change="rerun",
    )

    with add_tab:
        if st.session_state.get("manage_feedback", (None,))[0] == "add":
            _, msg = st.session_state.pop("manage_feedback")
            st.success(msg)

        with st.form("add_form"):
            values = {}
            left_col, right_col = st.columns(2)

            for index, column in enumerate(columns):
                target_col = left_col if index % 2 == 0 else right_col
                values[column] = render_field_input(target_col, column, is_number[column], "add")

            if st.form_submit_button("Add row"):
                errors = []
                for col, val in values.items():
                    ok, err_msg = validate_field(col, val)
                    if not ok:
                        errors.append(err_msg)

                new_id = str(values.get("id", "")).strip()
                if new_id and new_id in df["id"].astype(str).values:
                    errors.append("That Event ID already exists. Please use a unique ID.")

                if errors:
                    for err in errors:
                        st.error(err)
                else:
                    values["id"] = new_id
                    add_record(conn, values)
                    st.session_state["manage_feedback"] = ("add", f"Added earthquake record '{new_id}'.")
                    st.rerun()

    with edit_tab:
        if st.session_state.get("manage_feedback", (None,))[0] == "edit":
            _, msg = st.session_state.pop("manage_feedback")
            st.success(msg)

        row_id = st.number_input("Row ID to edit", min_value=1, step=1, key="edit_row_id")

        preview = df[df["row_id"] == int(row_id)]
        if not preview.empty:
            st.dataframe(preview, use_container_width=True, hide_index=True)
        else:
            st.caption("No row found with that ID.")

        column = st.selectbox(
            "Column to change",
            columns,
            format_func=lambda c: FIELD_INFO.get(c, (c,))[0],
            key="edit_col",
        )
        new_value = render_field_input(st, column, is_number[column], "edit_val")

        if st.button("Save change"):
            ok, err_msg = validate_field(column, new_value)
            if not ok:
                st.error(err_msg)
            elif column == "id" and str(new_value).strip() in df[df["row_id"] != int(row_id)]["id"].astype(str).values:
                st.error("Another record already uses that Event ID.")
            elif update_record(conn, int(row_id), column, new_value):
                st.session_state["manage_feedback"] = ("edit", f"Updated row {int(row_id)} ({column}).")
                st.rerun()
            else:
                st.error("No row has that ID.")

    with delete_tab:
        if st.session_state.get("manage_feedback", (None,))[0] == "delete":
            _, msg = st.session_state.pop("manage_feedback")
            st.success(msg)

        delete_id = st.number_input("Row ID to delete", min_value=1, step=1, key="delete_id")

        delete_preview = df[df["row_id"] == int(delete_id)]
        if not delete_preview.empty:
            st.dataframe(delete_preview, use_container_width=True, hide_index=True)
        else:
            st.caption("No row found with that ID.")

        sure = st.checkbox("Yes, delete it for good")
        if st.button("Delete row", disabled=not sure):
            if delete_record(conn, int(delete_id)):
                st.session_state["manage_feedback"] = ("delete", f"Deleted row {int(delete_id)}.")
                st.rerun()
            else:
                st.error("No row has that ID.")

conn.close()