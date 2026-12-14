"""

Add, edit, and delete earthquake records in the database.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login
from app_model.theme import apply_theme

st.set_page_config(page_title="Terra Pulse", layout="wide", page_icon= "./static/images/favicon.ico")
apply_theme()       # Apply the shared dark or light theme
require_login()     # Protect this page and keep the URL token on refresh

st.title("Manage Records")
conn = connect_database()

df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

with st.container(border=True):
    add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

    with add_tab:
        with st.form("add_form"):
            values = {}
            left_col, right_col = st.columns(2)

            # Place fields alternately into two columns so the form stays compact
            for index, column in enumerate(columns):
                target_col = left_col if index % 2 == 0 else right_col
                if is_number[column]:
                    values[column] = target_col.number_input(column, value=0.0)
                else:
                    values[column] = target_col.text_input(column)

            if st.form_submit_button("Add row"):
                add_record(conn, values)
                st.success("Row added.")
                st.rerun()

    with edit_tab:
        row_id = st.number_input("Row ID to edit", min_value=1, step=1, key="edit_id")

        # Show a preview of the selected row so the user can verify it first
        preview = df[df["row_id"] == int(row_id)]
        if not preview.empty:
            st.dataframe(preview, use_container_width=True, hide_index=True)
        else:
            st.caption("No row found with that ID.")

        column = st.selectbox("Column to change", columns, key="edit_col")
        if is_number[column]:
            new_value = st.number_input("New value", value=0.0, key="edit_number")
        else:
            new_value = st.text_input("New value", key="edit_text")

        if st.button("Save change"):
            if update_record(conn, int(row_id), column, new_value):
                st.success("Updated.")
                st.rerun()
            else:
                st.error("No row has that ID.")

    with delete_tab:
        delete_id = st.number_input("Row ID to delete", min_value=1, step=1, key="delete_id")

        # Show the exact row that will be removed
        delete_preview = df[df["row_id"] == int(delete_id)]
        if not delete_preview.empty:
            st.dataframe(delete_preview, use_container_width=True, hide_index=True)
        else:
            st.caption("No row found with that ID.")

        sure = st.checkbox("Yes, delete it for good")
        if st.button("Delete row", disabled=not sure):
            if delete_record(conn, int(delete_id)):
                st.success("Deleted.")
                st.rerun()
            else:
                st.error("No row has that ID.")

conn.close()