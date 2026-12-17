"""
This module help us to remember who is logged in
"""

import secrets
import streamlit as st
from app_model.db import connect_database
from app_model.users import get_user_by_token, set_session_token


def init_session():
    """Make sure login values exist, and restore login from URL token if refreshed."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""
        st.session_state["pending_user"] = None
        st.session_state["token"] = ""

        token = st.query_params.get("token")
        if token:
            conn = connect_database()
            user = get_user_by_token(conn, token)
            conn.close()
            if user is not None:
                st.session_state["logged_in"] = True
                st.session_state["username"] = user[1]
                st.session_state["role"] = user[3]
                st.session_state["token"] = token

    if "login_attempts" not in st.session_state:
        st.session_state["login_attempts"] = 0
    
    if "lockout_until" not in st.session_state:
        st.session_state["lockout_until"] = 0.0

def log_in(username, role):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role

    # 1. Create the token first
    token = secrets.token_urlsafe(16)

    # 2. Save it in app.db, session_state, and the URL
    conn = connect_database()
    set_session_token(conn, username, token)
    conn.close()
    
    st.session_state["token"] = token
    st.query_params["token"] = token

def log_out():
    # Clear the token from app.db and the URL so refresh stays logged out
    if st.session_state.get("username"):
        conn = connect_database()
        set_session_token(conn, st.session_state["username"], None)
        conn.close()
    st.query_params.clear()

    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""
    st.session_state["pending_user"] = None
    st.session_state["token"] = ""

def require_login():
    """Protect pages that need a login and show sidebar controls."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first to view this page.")
        if st.button("Go to Login"):
            st.switch_page("main.py")
        st.stop()

    # Keep the token in the URL when navigating between pages
    if st.session_state.get("token") and "token" not in st.query_params:
        st.query_params["token"] = st.session_state["token"]

    st.sidebar.write(f"Hello **{st.session_state['username']}**")
        
def pasword_strength_check(password):
    special_characters = "!@#$%^&*"
    counter = 0
    upper_case_letters = 0
    
    score = 0
    

    for character in special_characters:
        if character in password:
            counter +=1

    for char in password:
        if char.isupper():
            upper_case_letters +=1
            
    if len(password) < 8:
        st.write("password must be at least 8 characters")
    else:
        score+=1
    
    if counter == 0:
        st.write("password must contain a special character")
    else:
        score+=1
    
    if upper_case_letters == 0:
        st.write("Passwor must have atleast one upper case letter")
    else:
        score +=1
    
    return score
    
        