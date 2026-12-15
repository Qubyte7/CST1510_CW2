<div align="center">

# Terra Pulse

**An interactive earthquake monitoring dashboard and AI data assistant powered by live USGS seismic data.**

[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Live App](https://cst1510cw2-5aucsjhf78gradf3xuhj5f.streamlit.app/) · [Demo Video](https://link-to-video) · [Report a Bug](https://github.com/Qubyte7/CST1510_CW2/issues)

<img src="docs/dashboard.png" alt="Terra Pulse Dashboard screenshot" width="800">

</div>

---

## About

**Terra Pulse** solves the challenge of turning raw, complex seismic API feeds into clear visual insights for researchers, students, and disaster preparedness enthusiasts. It automatically pulls earthquake events (magnitude 2.5 and above) from the **USGS Earthquake Hazards Program GeoJSON API**, cleans and stores them in a local SQLite database, and presents them inside a protected multi page web app featuring an interactive world map, full record management, and a context aware Google Gemini AI assistant.

## Features

- **Multi Layered Authentication:** User registration with a live password strength meter, `bcrypt` salted password hashing, 3 attempt login lockout, TOTP two factor authentication with scannable QR codes (`pyotp`), 2FA verified password reset, and refresh persistent sessions.
- **SQLite Database:** Stores user accounts, earthquake records, and per user AI chat histories using parameterised SQL queries, with automatic startup seeding (`ensure_records_table`) for cloud deployment.
- **Object Oriented Data Analysis:** The `EarthquakeAnalyzer` class (`app_model/analyzer.py`) centralises timestamp conversion, coordinate parsing, filtering, KPI calculations, and AI prompt summary generation.
- **Interactive Dashboard:** Displays key metric cards (total quakes, max magnitude, tsunami alerts, average depth), a global Plotly scatter geo map, date range and magnitude filters, a daily timeline chart, and a magnitude distribution histogram.
- **Data Explorer & CRUD Manager:** Offers live search, column sorting, and CSV export (`1_Data.py`), alongside add, edit, and delete tabs with live row previews (`3_Manage.py`).
- **Terra Pulse AI Assistant:** Integrates Google Gemini (`gemini-3.5-flash-lite`) grounded in live dataset summaries with strict off topic guardrails and persistent conversation history stored per user in SQLite (`4_AI_Assistant.py`).
- **Custom Dark & Light Theme:** Provides a global sidebar theme toggle, rounded card surfaces, custom SVG branding, and embedded `SotechRegular` typography (`app_model/theme.py`).

## Tech Stack

| Area                 | Tools                                                           |
| -------------------- | --------------------------------------------------------------- |
| Language             | Python 3.12                                                     |
| Web App              | Streamlit                                                       |
| Database             | SQLite (`sqlite3`)                                              |
| Security             | `bcrypt`, `pyotp`, `qrcode`, `python-dotenv`, Streamlit Secrets |
| Data & Visualisation | `pandas`, `requests`, `plotly`                                  |
| AI                   | Google Gemini API (`google-genai`)                              |
| Testing              | `pytest` (14 unit tests using in memory SQLite & mock data)     |

## Getting Started

**Prerequisites:** Python 3.11+ and Git installed on your machine.

```bash
git clone https://github.com/Qubyte7/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download latest USGS earthquake data
python load_data.py                # load cleaned data into SQLite
streamlit run main.py
```

### Configuration

Create a `.env` file in the project root (or `.streamlit/secrets.toml`) to store your Gemini API key. **Never commit either file to GitHub.**

```env
GEMINI_API_KEY=your-gemini-api-key-here
```

### Running Tests

Run the automated test suite from the project root:

```bash
python -m pytest
```

## Usage

1. **Register** a new account (passwords must pass length, uppercase, and special character checks) and scan the **2FA QR code** in Google Authenticator or Authy.
2. **Log in** using your username, password, and 6 digit 2FA code (or reset a forgotten password in the **Forgot Password** tab using your 2FA code).
3. Open **Dashboard** to filter earthquakes by date range and minimum magnitude on the interactive world map.
4. Open **Data** to live search, sort, and export filtered records as CSV.
5. Open **Manage** to preview, add, edit, or delete earthquake records.
6. Open **AI Assistant** to ask questions about the seismic data and continue past conversations.

<img src="docs/login.png" alt="Terra Pulse Login page" width="400"> <img src="docs/ai_page.png" alt="Terra Pulse AI Assistant page" width="400">

## Project Structure

```text
CST1510_CW2/
├── main.py                      # Entry point (auth, 2FA, password reset)
├── pages/
│   ├── 1_Data.py                # Search, sort, and CSV export
│   ├── 2_Dashboard.py           # KPIs, Plotly map, and charts
│   ├── 3_Manage.py              # CRUD forms with row previews
│   └── 4_AI_Assistant.py        # Gemini AI chat with SQLite history
├── app_model/
│   ├── __init__.py
│   ├── analyzer.py              # EarthquakeAnalyzer class (cleaning, KPIs, summaries)
│   ├── chat.py                  # AI conversation persistence
│   ├── db.py                    # SQLite connection helper
│   ├── records.py               # Earthquake CRUD and cloud auto init
│   ├── schema.py                # Table creation and safe migrations
│   ├── session.py               # Session state, lockout, URL token restore
│   ├── theme.py                 # Dark/Light theme, custom font & SVG logo
│   └── users.py                 # User CRUD, bcrypt hashing, session tokens
├── tests/
│   ├── test_auth.py             # Auth & password hashing tests
│   ├── test_fetch_data.py       # API normalisation & cleaning tests
│   └── test_records.py          # Database CRUD tests
├── static/
│   ├── fonts/SotechRegular.ttf  # Custom brand font
│   └── images/                  # Logo SVG & favicon ICO
├── docs/                        # Screenshots for README
├── DATA/                        # Local CSV and SQLite database
├── .streamlit/
│   └── config.toml              # Base Streamlit theme
├── fetch_data.py                # Fetches and cleans USGS GeoJSON feed
├── load_data.py                 # Loads CSV into SQLite
├── pytest.ini                   # Pytest root path config
├── requirements.txt
├── .gitignore
└── README.md
```

## Security

- Passwords are hashed and salted with **bcrypt** (`gensalt` and `checkpw`); plain text passwords are never stored.
- All SQL queries use **parameterised placeholders (`?`)** and column name allowlisting (`_check_column`) to prevent SQL injection.
- Two factor authentication (**TOTP via `pyotp`**) protects login and password resets, alongside a 3 attempt login lockout.
- API keys are kept in `.env` or Streamlit Secrets and excluded from version control via `.gitignore`.
- Protected pages call `require_login()` to block logged out access and restore sessions securely using database backed random tokens.

## Deployment

This app is deployed on **Streamlit Community Cloud**:

1. Push the repository to GitHub (excluding `.env`, `secrets.toml`, and `DATA/app.db`).
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) with `main.py` as the entry point.
3. Add `GEMINI_API_KEY = "..."` under _App Settings → Secrets_.
4. On first launch, `ensure_records_table()` automatically populates `DATA/app.db` from `DATA/raw.csv` or the live USGS API.

## Author

**Shami** · [GitHub](https://github.com/Qubyte7/CST1510_CW2)
Built for **CST1510**.

## Acknowledgements

- **Data:** [USGS Earthquake Hazards Program API](https://earthquake.usgs.gov/fdsnws/event/1/query)
- **Libraries:** [Streamlit](https://docs.streamlit.io/), [Plotly](https://plotly.com/python/), [pandas](https://pandas.pydata.org/), [bcrypt](https://pypi.org/project/bcrypt/), [PyOTP](https://pyauth.github.io/pyotp/), [Google GenAI SDK](https://pypi.org/project/google-genai/), [pytest](https://docs.pytest.org/)
- **Generative AI:** Used assistively for debugging, refactoring guidance, UI theming advice, and test scaffolding; all integration, architecture decisions, and explanations are my own.
