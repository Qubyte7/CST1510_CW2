import streamlit as st

DARK_THEME = {
    "bg": "#0D0E12",
    "sidebar_bg": "#13151B",
    "card": "#16181E",
    "input_bg": "#1E2028",
    "border": "#262933",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "accent": "#7C5CFF",
    "shadow": "none",
}

LIGHT_THEME = {
    "bg": "#EEF1F6",          # soft cool gray canvas (easy on the eyes)
    "sidebar_bg": "#F7F8FB",  # slightly lighter sidebar
    "card": "#FFFFFF",        # crisp white cards floating on the gray canvas
    "input_bg": "#F8FAFC",
    "border": "#E2E6EF",
    "text": "#111827",
    "muted": "#6B7280",
    "accent": "#7C5CFF",
    "shadow": "0 2px 8px rgba(15, 23, 42, 0.04)",
}


def apply_theme():
    """Render the sidebar theme toggle and inject consistent CSS for the active page."""
    # Remember the user's theme choice across reruns and pages
    if "dark_mode" not in st.session_state:
        st.session_state["dark_mode"] = True

    st.sidebar.toggle("Dark mode", key="dark_mode")
    palette = DARK_THEME if st.session_state["dark_mode"] else LIGHT_THEME

    st.markdown(
        f"""
        <style>
        /* Main app background and text */
        [data-testid="stAppViewContainer"] {{
            background-color: {palette["bg"]};
            color: {palette["text"]};
        }}

        [data-testid="stHeader"] {{
            background-color: transparent;
        }}

        /* Headings, labels, and normal text */
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stAppViewContainer"] .stMarkdown p {{
            color: {palette["text"]};
        }}

        /* Sidebar surface, nav links, and toggle label */
        [data-testid="stSidebar"] {{
            background-color: {palette["sidebar_bg"]};
            border-right: 1px solid {palette["border"]};
        }}
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p {{
            color: {palette["text"]} !important;
        }}

        /* Active page pill in the sidebar */
        [data-testid="stSidebarNav"] a[aria-current="page"] {{
            background-color: rgba(124, 92, 255, 0.12);
            border-radius: 10px;
        }}
        [data-testid="stSidebarNav"] a[aria-current="page"] span {{
            color: {palette["accent"]} !important;
            font-weight: 600;
        }}

        /* Rounded cards whenever you use st.container(border=True) */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {palette["card"]};
            border: 1px solid {palette["border"]};
            border-radius: 16px;
            padding: 0.75rem;
            box-shadow: {palette["shadow"]};
        }}

        /* Input boxes (text_input, password, etc.) */
        [data-baseweb="input"] > div {{
            background-color: {palette["input_bg"]} !important;
            border: 1px solid {palette["border"]} !important;
            border-radius: 10px !important;
        }}
        [data-baseweb="input"] input {{
            color: {palette["text"]} !important;
            -webkit-text-fill-color: {palette["text"]} !important;
        }}

        /* Tabs */
        button[data-baseweb="tab"] {{
            color: {palette["muted"]} !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {palette["accent"]} !important;
        }}

        /* Buttons with electric violet accent */
        div.stButton > button, div.stFormSubmitButton > button {{
            background-color: {palette["accent"]};
            color: #FFFFFF;
            border: none;
            border-radius: 10px;
            font-weight: 600;
        }}
        div.stButton > button:hover, div.stFormSubmitButton > button:hover {{
            opacity: 0.9;
            color: #FFFFFF;
        }}
        /* KPI metric labels and values */
        [data-testid="stMetricLabel"],
        [data-testid="stMetricValue"] {{
            color: {palette["text"]} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )