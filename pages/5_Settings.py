"""
pages/5_Settings.py
Tabbed settings page for user security, data management, and appearance.
"""

import io
from pathlib import Path
import pyotp
import qrcode
import streamlit as st

from app_model.chat import clear_chat_history
from app_model.db import connect_database
from app_model.records import load_csv
from app_model.schema import ai_chat_history
from app_model.session import log_out, pasword_strength_check, require_login
from app_model.theme import apply_theme
from app_model.users import get_user, login_user, update_password
from fetch_data import PARAMS, RECORDS_KEY, URL, get_data, make_table, save_data, tidy_data

st.set_page_config(
    page_title="Terra Pulse | Settings",
    page_icon="static/images/favicon.ico",
    layout="wide",
)
require_login()
apply_theme()

st.title("Settings")

conn = connect_database()
ai_chat_history(conn)

user_tab, data_tab, appearance_tab = st.tabs(["User", "Data", "Appearance"])

with user_tab:
    # Section 1: Reveal 2FA QR code
    with st.container(border=True):
        st.subheader("Two Factor Authentication")
        st.caption("Need to set up a new phone? Reveal your QR code below.")
        reveal_qr = st.toggle("Reveal 2FA QR Code", value=False)

        if reveal_qr:
            user = get_user(conn, st.session_state["username"])
            if user is not None and user[4] is not None:
                uri = pyotp.totp.TOTP(user[4]).provisioning_uri(
                    name=user[1], issuer_name="Terra Pulse"
                )
                img = qrcode.make(uri)
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                st.image(
                    buf.getvalue(),
                    width=220,
                    caption="Scan this QR code in Google Authenticator or Authy",
                )
            else:
                st.info("Two factor authentication is not set up for this account.")

    # Section 2: Update password with live strength meter
    with st.container(border=True):
        st.subheader("Update Password")
        current_pw = st.text_input("Current password", type="password", key="settings_current_pw")
        new_pw = st.text_input(
            "New password (8+ characters)",
            type="password",
            live=True,
            key="settings_new_pw",
        )

        score = 0
        if new_pw:
            score = pasword_strength_check(new_pw)
            st.progress(score / 3)
            if score <= 1:
                st.error("Strength: Weak")
            elif score == 2:
                st.warning("Strength: Medium")
            else:
                st.success("Strength: Strong")

        confirm_pw = st.text_input("Confirm new password", type="password", key="settings_confirm_pw")

        if st.button("Update Password"):
            ok, _ = login_user(conn, st.session_state["username"], current_pw)
            if not ok:
                st.error("Your current password is incorrect.")
            elif score < 3:
                st.error("Please choose a stronger password before updating.")
            elif new_pw != confirm_pw:
                st.error("The new passwords do not match.")
            else:
                update_password(conn, st.session_state["username"], new_pw)
                st.success("Your password has been updated.")

    # Section 3: Account summary and Logout
    with st.container(border=True):
        st.subheader("Account")
        st.write(f"Signed in as **{st.session_state['username']}** (Role: `{st.session_state['role']}`)")
        if st.button("Log out"):
            conn.close()
            log_out()
            st.switch_page("main.py")

with data_tab:
    # Section 1: Refresh earthquake data from USGS API
    with st.container(border=True):
        st.subheader("Refresh Earthquake Data")
        st.caption("Pull the latest magnitude 2.5+ earthquakes directly from the USGS API.")
        if st.button("Refresh USGS Data"):
            with st.spinner("Fetching latest earthquakes from USGS..."):
                data = get_data(URL, PARAMS)
                if data is not None:
                    table = make_table(data, RECORDS_KEY)
                    table = tidy_data(table)
                    raw_path = Path("DATA/raw.csv")
                    save_data(table, raw_path)
                    total_loaded = load_csv(conn, raw_path)
                    st.success(f"Database updated with {total_loaded} earthquake records.")
                else:
                    st.error("Could not reach the USGS API. Please try again later.")

    # Section 2: Clear AI chat history
    with st.container(border=True):
        st.subheader("AI Chat History")
        st.caption("Remove all saved conversations between your account and Terra Pulse AI.")
        confirm_clear = st.checkbox("Confirm clearing all my AI chat messages")
        if st.button("Clear AI Chat History", disabled=not confirm_clear):
            clear_chat_history(conn, st.session_state["username"])
            st.session_state["chat_messages"] = []
            st.success("Your AI chat history has been cleared.")

with appearance_tab:
    with st.container(border=True):
        st.subheader("Theme")
        current_dark = st.session_state.get("is_dark", True)
        new_dark = st.toggle("Dark mode", value=current_dark)
        if new_dark != current_dark:
            st.session_state["is_dark"] = new_dark
            st.rerun()

conn.close()