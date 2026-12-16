import base64
from pathlib import Path
import streamlit as st

LOGO_PATH = "static/images/tera_pulse_logo.svg"
FONT_PATH = "static/fonts/SotechRegular.ttf"


def _to_base64(file_path):
    """Read a local file and return a base64 string, or None if missing."""
    path = Path(file_path)
    if not path.exists():
        return None
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def _build_font_css():
    """Create a @font-face rule from SotechRegular.ttf."""
    font_b64 = _to_base64(FONT_PATH)
    if not font_b64:
        return ""

    return f"""
    @font-face {{
        font-family: 'SotechRegular';
        src: url(data:font/ttf;base64,{font_b64}) format('truetype');
        font-weight: normal;
        font-style: normal;
    }}
    """


def is_dark_theme():
    """Check whether the user's active Streamlit theme is dark."""
    return st.context.theme.type == "dark"


def apply_theme():
    """Render the custom sidebar navigation, branding, and custom font."""
    is_logged_in = st.session_state.get("logged_in", False)
    font_css = _build_font_css()

    if is_logged_in:
        logo_b64 = _to_base64(LOGO_PATH)
        logo_html = (
            f'<img src="data:image/svg+xml;base64,{logo_b64}" '
            f'style="width: 42px; height: 42px; object-fit: contain;" />'
            if logo_b64
            else ""
        )

        st.sidebar.markdown(
            f"""
            <div style="display: flex; align-items: center; gap: 12px; padding: 4px 0 18px 0;">
                {logo_html}
                <span style="
                    font-family: 'SotechRegular', sans-serif;
                    font-size: 1.5rem;
                    font-weight: 700;
                    letter-spacing: 0.5px;
                ">Terra Pulse</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.sidebar.page_link("pages/2_Dashboard.py", label="Dashboard", icon=":material/dashboard:")
        st.sidebar.page_link("pages/1_Data.py", label="Data Explorer", icon=":material/table_chart:")
        st.sidebar.page_link("pages/3_Manage.py", label="Manage Records", icon=":material/edit_note:")
        st.sidebar.page_link("pages/4_AI_Assistant.py", label="AI Assistant", icon=":material/smart_toy:")

        st.sidebar.divider()
        st.sidebar.page_link("pages/5_Settings.py", label="Settings", icon=":material/settings:")
        sidebar_css = ""
    else:
        sidebar_css = """
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"] {
            display: none;
        }
        """

    st.markdown(
        f"""
        <style>
        {font_css}
        {sidebar_css}

        [data-testid="stAppViewContainer"] h1 {{
            font-family: 'SotechRegular', sans-serif;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )