import pandas as pd
import streamlit as st

from src.config import CLEANED_PATH, DATA_DIR
from src.utils import load_deliveries, load_matches


def _strip_string_columns(df):
    """Strip whitespace from every string-like column in a dataframe."""
    for column in df.select_dtypes(include=["object", "string"]).columns:
        df[column] = df[column].astype("string").str.strip()
    return df


def clean_matches(df):
    """Apply the required cleaning rules to matches data."""
    cleaned = df.copy()
    cleaned["city"] = cleaned["city"].fillna("Unknown")
    cleaned["winner"] = cleaned["winner"].replace("", pd.NA)
    cleaned = cleaned.dropna(subset=["winner"]).copy()
    for column in ["player_of_match", "umpire1", "umpire2"]:
        cleaned[column] = cleaned[column].fillna("Unknown")
    return _strip_string_columns(cleaned)


def clean_deliveries(df):
    """Apply the required cleaning rules to deliveries data."""
    cleaned = df.copy()
    for column in ["player_dismissed", "dismissal_kind", "fielder"]:
        cleaned[column] = cleaned[column].fillna("")
    numeric_columns = cleaned.select_dtypes(include=["number"]).columns
    cleaned[numeric_columns] = cleaned[numeric_columns].fillna(0)
    return _strip_string_columns(cleaned)


def run_preprocessing():
    """Create a cleaned match-level CSV for dashboard and model use."""
    try:
        DATA_DIR.mkdir(exist_ok=True)
        matches_df = clean_matches(load_matches())
        deliveries_df = clean_deliveries(load_deliveries())
        summary = matches_df.copy()
        runs = deliveries_df.groupby("match_id", as_index=False)["total_runs"].sum()
        runs = runs.rename(columns={"match_id": "id", "total_runs": "match_total_runs"})
        summary = summary.merge(runs, on="id", how="left")
        summary["match_total_runs"] = summary["match_total_runs"].fillna(0).astype(int)
        summary.to_csv(CLEANED_PATH, index=False)
        print(f"Preprocessing complete. Cleaned data shape: {summary.shape}")
    except Exception as exc:
        st.error(f"Unable to preprocess IPL data: {exc}")
        raise
