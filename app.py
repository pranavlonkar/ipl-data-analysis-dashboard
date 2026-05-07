import os

import streamlit as st

from scripts.download_data import download_ipl_data
from src.config import CLEANED_PATH, MODEL_PATH
from src.data_preprocessing import run_preprocessing
from src.train_model import train_model
from src.utils import check_data_exists, get_seasons, inject_css, load_matches


def configure_kaggle_from_secrets():
    """Load Kaggle credentials from Streamlit Cloud secrets when available."""
    try:
        username = st.secrets.get("KAGGLE_USERNAME")
        key = st.secrets.get("KAGGLE_KEY")
    except Exception:
        return
    if username and key:
        os.environ["KAGGLE_USERNAME"] = str(username)
        os.environ["KAGGLE_KEY"] = str(key)


st.set_page_config(page_title="IPL Dashboard", page_icon="🏏", layout="wide")
inject_css()

st.title("IPL Data Analysis & Winner Prediction Dashboard")

if not check_data_exists():
    configure_kaggle_from_secrets()
    with st.spinner("Downloading IPL dataset from Kaggle..."):
        try:
            download_ipl_data()
        except Exception as exc:
            st.error(
                "ERROR: Kaggle download failed.\n"
                "Please configure Kaggle credentials in Streamlit Cloud secrets "
                "or place matches.csv and deliveries.csv in the data/ folder."
            )
            st.code(
                'KAGGLE_USERNAME = "your_kaggle_username"\n'
                'KAGGLE_KEY = "your_kaggle_api_key"',
                language="toml",
            )
            st.caption(str(exc))
            st.stop()

if not CLEANED_PATH.exists():
    with st.spinner("Preprocessing IPL data..."):
        run_preprocessing()

if not MODEL_PATH.exists():
    with st.spinner("Training winner prediction model..."):
        train_model()

matches_df = load_matches()
seasons = get_seasons(matches_df)

with st.sidebar:
    st.title("IPL Dashboard")
    if seasons:
        st.caption(f"Seasons: {min(seasons)} - {max(seasons)}")
    st.metric("Total Matches", f"{len(matches_df):,}")

st.markdown(
    """
    Explore historical IPL results, team performance, player statistics,
    season points tables, and a machine-learning winner prediction workflow
    trained on the Kaggle IPL dataset.
    """
)

cols = st.columns(3)
with cols[0]:
    st.markdown(
        '<div class="metric-card"><div class="value">6</div><div class="label">Analysis Pages</div></div>',
        unsafe_allow_html=True,
    )
with cols[1]:
    st.markdown(
        f'<div class="metric-card"><div class="value">{len(seasons)}</div><div class="label">IPL Seasons</div></div>',
        unsafe_allow_html=True,
    )
with cols[2]:
    st.markdown(
        '<div class="metric-card"><div class="value">ML</div><div class="label">Winner Prediction</div></div>',
        unsafe_allow_html=True,
    )

st.subheader("Quick Start")
st.write("Use the sidebar navigation to open Home, Match Prediction, Team Analysis, Player Stats, Points Table, or Historical Data.")
st.write("The first run automatically downloads, preprocesses, and trains when Kaggle credentials are configured.")
