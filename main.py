"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out, pasword_strength_check
from app_model.users import get_user, login_user, register_user

st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

st.title("CST1510 Data App")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
            if st.session_state["login_attempts"] >= 3:
                st.error("Too many failed login attempts.")
                if st.button("Reset attempts"):
                    st.session_state["login_attempts"] = 0
                    st.rerun()
            else:
                with st.form("login_form"):
                    username = st.text_input("Username")
                    password = st.text_input("Password", type="password")
                    submitted = st.form_submit_button("Log in")

                if submitted:
                    ok, message = login_user(conn, username, password)
                    if ok:
                        user = get_user(conn, username.strip())
                        log_in(user[1], user[3])
                        st.session_state["login_attempts"] = 0
                        st.rerun()
                    else:
                        st.session_state["login_attempts"] += 1
                        if st.session_state["login_attempts"] >= 3:
                            st.rerun()
                        st.error(message)
                        st.write(f"Attempts used: {st.session_state['login_attempts']} / 3")
                        
    with register_tab:
            new_name = st.text_input("Choose a username")
            new_password = st.text_input(
                "Choose a password (8+ characters)", type="password", live=True
            )

            score = 0
            if new_password:
                score = pasword_strength_check(new_password)
                st.progress(score / 3)
                if score <= 1:
                    st.error("Strength: Weak")
                elif score == 2:
                    st.warning("Strength: Medium")
                else:
                    st.success("Strength: Strong")

            confirm = st.text_input("Confirm password", type="password")
            registered = st.button("Register")

            if registered:
                if score < 3:
                    st.error("Please choose a stronger password before registering.")
                elif new_password != confirm:
                    st.error("The two passwords do not match.")
                else:
                    ok, message = register_user(conn, new_name, new_password)
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)

conn.close()