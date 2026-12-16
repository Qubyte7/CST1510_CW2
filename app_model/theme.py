import base64
from pathlib import Path
import streamlit as st


LOGO_PATH = "./static/images/tera_pulse_logo.svg"
FONT_PATH = "./static/fonts/SotechRegular.ttf"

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
    "bg": "#EEF1F6",
    "sidebar_bg": "#F7F8FB",
    "card": "#FFFFFF",
    "input_bg": "#F8FAFC",
    "border": "#E2E6EF",
    "text": "#111827",
    "muted": "#6B7280",
    "accent": "#7C5CFF",
    "shadow": "0 2px 8px rgba(15, 23, 42, 0.04)",
}


def _to_base64(file_path):
    """Read a local file and return a base64 string, or None if missing."""
    path = Path(file_path)
    if not path.exists():
        return None
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def _build_font_css():
    """Create a @font-face rule from a local .ttf, .otf, or .woff2 file."""
    font_b64 = _to_base64(FONT_PATH)
    if not font_b64:
        return ""

    ext = Path(FONT_PATH).suffix.lower()
    format_map = {
        ".ttf": "truetype",
        ".otf": "opentype",
        ".woff2": "woff2",
        ".woff": "woff",
    }
    font_format = format_map.get(ext, "truetype")
    mime_ext = ext.lstrip(".")

    return f"""
    @font-face {{
        font-family: 'TerraBrandFont';
        src: url(data:font/{mime_ext};base64,{font_b64}) format('{font_format}');
        font-weight: normal;
        font-style: normal;
    }}
    """


def apply_theme():
    """Render the custom sidebar brand, theme toggle, and consistent CSS."""
    if "is_dark" not in st.session_state:
        st.session_state["is_dark"] = True

    is_logged_in = st.session_state.get("logged_in", False)
    palette = DARK_THEME if st.session_state["is_dark"] else LIGHT_THEME
    font_css = _build_font_css()

    if is_logged_in:
            # 1. Top of sidebar: Logo and Terra Pulse title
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
                        color: {palette["text"]};
                    ">Terra Pulse</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # 2. Middle of sidebar: Main navigation links
            st.sidebar.page_link("pages/2_Dashboard.py", label="Dashboard", icon=":material/dashboard:")
            st.sidebar.page_link("pages/1_Data.py", label="Data Explorer", icon=":material/table_chart:")
            st.sidebar.page_link("pages/3_Manage.py", label="Manage Records", icon=":material/edit_note:")
            st.sidebar.page_link("pages/4_AI_Assistant.py", label="AI Assistant", icon=":material/smart_toy:")

            # 3. Bottom of sidebar: Divider and Settings link with icon
            st.sidebar.divider()
            st.sidebar.page_link("pages/5_Settings.py", label="Settings", icon=":material/settings:")

            sidebar_css = ""
    else:
        sidebar_css = """
        /* Hide the sidebar completely on the login and register screen */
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

        /* Apply your custom font to page titles too */
        [data-testid="stAppViewContainer"] h1 {{
            font-family: 'TerraBrandFont', sans-serif;
        }}

        /* KPI metric labels and values */
        [data-testid="stMetricLabel"],
        [data-testid="stMetricValue"] {{
            color: {palette["text"]} !important;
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

        /* Input boxes such as text_input and number_input */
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
        </style>
        """,
        unsafe_allow_html=True,
    )