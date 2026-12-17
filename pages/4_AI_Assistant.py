"""
pages/4_AI_Assistant.py
Terra Pulse: Context aware AI assistant grounded in earthquake data.
"""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import streamlit as st

from app_model.analyzer import EarthquakeAnalyzer
from app_model.chat import get_chat_history, save_chat_message
from app_model.db import connect_database
from app_model.records import ensure_records_table, get_all_records
from app_model.schema import ai_chat_history
from app_model.session import require_login
from app_model.theme import apply_theme

# 1. Page Configuration and Security
st.set_page_config(
    page_title="Terra Pulse | AI Assistant",
    page_icon="static/images/favicon.ico",
    layout="wide",
)
require_login()
apply_theme()

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    try:
        api_key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        api_key = None

if not api_key:
    st.error("Missing GEMINI_API_KEY in your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

# 2. Database Connection and Schema Setup
conn = connect_database()
ai_chat_history(conn)
ensure_records_table(conn)

df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    conn.close()
    st.stop()

# 3. Build Live Data Context using EarthquakeAnalyzer
analyzer = EarthquakeAnalyzer(df)
data_summary = analyzer.build_ai_summary()

# 4. System Instruction: Your 4 Rules + Live Data Summary
SYSTEM_INSTRUCTION = f"""
You are the AI assistant for Terra Pulse, an earthquake data application.

RULES:
1. You answer user questions about earthquake data represented in this app (Terra Pulse).
2. Terra Pulse provides insights on earthquakes using id, mag, time, location, alert, tsunami, sig, nst, magtype, and geometry_coordinates.
3. You have access to utilize the charts, graphs, metrics, and dataset summary provided below.
4. Every answer must reflect the data the site has. If a user asks an unrelated or off-topic question (e.g. recipes, code, general trivia, politics), politely decline and remind them that you can only answer questions about the earthquake data represented in the app.

{data_summary}
"""

# 5. UI Header
st.title("Terra Pulse AI Assistant")

username = st.session_state["username"]

# Initialize chat in session_state from SQLite on first load
if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = get_chat_history(conn, username)

# 6. Render Previous Conversation
for msg in st.session_state["chat_messages"]:
    avatar_icon = "static/images/tera_pulse_logo.svg" if msg["role"] == "assistant" else None
    with st.chat_message(msg["role"], avatar=avatar_icon):
        st.write(msg["content"])

# 7. Chat Input and Gemini Response Generation
user_prompt = st.chat_input("Ask about earthquake trends, locations, or magnitudes...")

if user_prompt:
    st.session_state["chat_messages"].append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.write(user_prompt)
    save_chat_message(conn, username, "user", user_prompt)

    with st.chat_message("assistant", avatar="static/images/tera_pulse_logo.svg"):
        with st.spinner("Analyzing earthquake data..."):
            try:
                response = client.models.generate_content(
                    model="models/gemini-3.5-flash-lite",
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.3,
                    ),
                )
                ai_reply = response.text
                st.write(ai_reply)

                st.session_state["chat_messages"].append(
                    {"role": "assistant", "content": ai_reply}
                )
                save_chat_message(conn, username, "assistant", ai_reply)

            except Exception as e:
                st.error(f"Error communicating with Gemini: {e}")

conn.close()