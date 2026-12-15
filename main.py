"""
This is the landing page for the user to register and login

"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out, pasword_strength_check
from app_model.users import get_user, login_user, register_user, update_password
from app_model.theme import apply_theme
from app_model.records import ensure_records_table
import io
import pyotp
import qrcode

st.set_page_config(page_title="Terra Pulse", layout="wide")
apply_theme()
init_session()

conn = connect_database()
create_user_table(conn)
ensure_records_table(conn)

st.image("./static/images/tera_pulse_logo.svg")
st.title("Terra Pulse")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab, forgot_tab = st.tabs(["Log in", "Register", "Forgot Password"])

    with login_tab:
            if st.session_state["login_attempts"] >= 3:
                st.error("Too many failed login attempts.")
                if st.button("Reset attempts"):
                    st.session_state["login_attempts"] = 0
                    st.rerun()

            elif st.session_state["pending_user"] is not None:
                
                # Step 2 of login: ask for the 6-digit 2FA code
                pending = st.session_state["pending_user"]
                st.info(f"Password verified for **{pending['username']}**. Enter your 2FA code.")
                otp_code = st.text_input("6-digit Authenticator code")

                if st.button("Verify 2FA"):
                    totp = pyotp.TOTP(pending["secret"])
                    if totp.verify(otp_code.strip()):
                        # 2FA passed: complete login and clear waiting room
                        log_in(pending["username"], pending["role"])
                        st.session_state["pending_user"] = None
                        st.session_state["login_attempts"] = 0
                        st.rerun()
                    else:
                        st.error("Invalid or expired 2FA code.")

                if st.button("Cancel"):
                    st.session_state["pending_user"] = None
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
                        if user[4] is None:
                            # Legacy account created before 2FA existed: log in directly
                            log_in(user[1], user[3])
                            st.session_state["login_attempts"] = 0
                            st.rerun()
                        else:
                            # Save user in waiting room and rerun to show 2FA box
                            st.session_state["pending_user"] = {
                                "username": user[1],
                                "role": user[3],
                                "secret": user[4],
                            }
                            st.rerun()
                    else:
                        st.session_state["login_attempts"] += 1
                        if st.session_state["login_attempts"] >= 3:
                            st.rerun()
                        st.error(message)
                        st.write(f"Attempts used: {st.session_state['login_attempts']} / 3")
                                        
    with register_tab:
            new_name = st.text_input("Username")
            new_password = st.text_input(
                "Password (8+ characters)", type="password", live=True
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
                        
                        # lets get the user so that we can get totp secret
                        new_user = get_user(conn, new_name.strip())
                        secret = new_user[4]
                        
                        # create the standard otpauth:// link for Authenticator apps
                        uri = pyotp.totp.TOTP(secret).provisioning_uri(
                            name=new_user[1], issuer_name="Terra Pulse"
                        )
                        # Render QR code in memory
                        img = qrcode.make(uri)
                        buf = io.BytesIO()
                        img.save(buf, format="PNG")
                        st.image(buf.getvalue(), caption="Scan this QR code in Google Authenticator or Authy")
                    else:
                        st.error(message)

    with forgot_tab:
        reset_name = st.text_input("Username", key="forgot_username")
        reset_otp = st.text_input("6-digit Authenticator code", key="forgot_otp")
        reset_pw = st.text_input("New password", type="password", live=True, key="forgot_pw")

        reset_score = 0
        if reset_pw:
            reset_score = pasword_strength_check(reset_pw)

        reset_confirm = st.text_input("Confirm new password", type="password", key="forgot_confirm")

        if st.button("Reset Password"):
            user = get_user(conn, reset_name.strip())
            if user is None:
                st.error("User not found.")
            elif user[4] is None:
                st.error("2FA is not set up for this account.")
            elif not pyotp.TOTP(user[4]).verify(reset_otp.strip()):
                st.error("Invalid or expired 2FA code.")
            elif reset_score < 3:
                st.error("Please choose a stronger password.")
            elif reset_pw != reset_confirm:
                st.error("The two passwords do not match.")
            else:
                # Save new hashed password and unlock any failed login attempts
                update_password(conn, user[1], reset_pw)
                st.session_state["login_attempts"] = 0
                st.success("Password updated! You can now log in.")

conn.close()