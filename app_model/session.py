"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)
"""

import streamlit as st


def init_session():
    """Make sure the three login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""
        st.session_state["login_attempts"]=0
    
    if "login_attempts" not in st.session_state:
        st.session_state["login_attempts"] = 0    
        
    if "pending_user" not in st.session_state:
        st.session_state["pending_user"] = None  # holds user info while waiting for 2FA
    


def log_in(username, role, ):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role



def log_out():
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""
    st.session_state["pending_user"] = None


def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")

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
    
        