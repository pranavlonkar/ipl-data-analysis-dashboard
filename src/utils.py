import pandas as pd
import streamlit as st

from src.config import DELIVERIES_PATH, MATCHES_PATH


PAGE_CSS = """
<style>
.stApp { background-color: #0E1117; }
section[data-testid="stSidebar"] { background-color: #161B22; }
.metric-card {
    background: #1E2329;
    border-radius: 12px;
    padding: 1.5rem;
    border: 1px solid #30363D;
    text-align: center;
    transition: border-color 0.2s ease;
}
.metric-card:hover { border-color: #F4A261; }
.metric-card .value {
    font-size: 2rem;
    font-weight: 700;
    color: #F4A261;
}
.metric-card .label {
    font-size: 0.85rem;
    color: #8B949E;
    margin-top: 4px;
}
h1, h2, h3 { color: #E6EDF3 !important; }
.stButton > button {
    background: #F4A261 !important;
    color: #000 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    border: none !important;
    padding: 0.5rem 2rem !important;
}
.stButton > button:hover { background: #E76F51 !important; }
</style>
"""


def inject_css():
    """Apply the shared premium dark Streamlit styling."""
    st.markdown(PAGE_CSS, unsafe_allow_html=True)


def _strip_string_columns(df):
    """Strip whitespace from every string-like column in a dataframe."""
    for column in df.select_dtypes(include=["object", "string"]).columns:
        df[column] = df[column].astype("string").str.strip()
    return df


@st.cache_data(ttl=3600)
def load_matches():
    """Load and clean the IPL matches dataset."""
    try:
        df = pd.read_csv(MATCHES_PATH)
        df["city"] = df["city"].fillna("Unknown")
        df["winner"] = df["winner"].replace("", pd.NA)
        df = df.dropna(subset=["winner"]).copy()
        for column in ["player_of_match", "umpire1", "umpire2"]:
            df[column] = df[column].fillna("Unknown")
        df = _strip_string_columns(df)
        return df
    except Exception as exc:
        st.error(f"Unable to load matches data: {exc}")
        return pd.DataFrame()


@st.cache_data(ttl=3600)
def load_deliveries():
    """Load and clean the IPL deliveries dataset."""
    try:
        df = pd.read_csv(DELIVERIES_PATH)
        for column in ["player_dismissed", "dismissal_kind", "fielder"]:
            df[column] = df[column].fillna("")
        numeric_columns = df.select_dtypes(include=["number"]).columns
        df[numeric_columns] = df[numeric_columns].fillna(0)
        df = _strip_string_columns(df)
        return df
    except Exception as exc:
        st.error(f"Unable to load deliveries data: {exc}")
        return pd.DataFrame()


def get_seasons(df):
    """Return sorted IPL seasons from a matches dataframe."""
    if df.empty or "season" not in df:
        return []
    return sorted(df["season"].dropna().astype(int).unique().tolist())


def get_teams(df):
    """Return sorted unique teams from team1 and team2 columns."""
    if df.empty:
        return []
    teams = pd.concat([df["team1"], df["team2"]]).dropna().unique()
    return sorted(teams.tolist())


def get_venues(df):
    """Return sorted unique venues from a matches dataframe."""
    if df.empty or "venue" not in df:
        return []
    return sorted(df["venue"].dropna().unique().tolist())


def get_cities(df):
    """Return sorted unique cities from a matches dataframe."""
    if df.empty or "city" not in df:
        return []
    return sorted(df["city"].dropna().unique().tolist())


def format_pct(val):
    """Format a decimal or percentage-like value to one decimal percent."""
    return f"{val:.1f}%"


def safe_divide(a, b, default=0.0):
    """Safely divide two numbers with a configurable default."""
    try:
        return float(a) / float(b) if b else default
    except (TypeError, ValueError, ZeroDivisionError):
        return default


def check_data_exists():
    """Return True when both required Kaggle CSV files exist."""
    return MATCHES_PATH.exists() and DELIVERIES_PATH.exists()
