import pandas as pd
import streamlit as st

from src.charts import economy_rate_chart, strike_rate_chart, top_batsmen_chart, top_bowlers_chart
from src.utils import inject_css, load_deliveries, safe_divide


st.set_page_config(page_title="Player Stats", page_icon="🏏", layout="wide")
inject_css()

deliveries_df = load_deliveries()

st.title("Player Stats")


def batting_table(df, stat):
    """Build the top batting table for the selected metric."""
    if stat == "strike rate":
        legal = df[df["wide_runs"] == 0]
        grouped = legal.groupby("batsman").agg(Runs=("batsman_runs", "sum"), Balls=("ball", "count")).reset_index()
        grouped = grouped[grouped["Balls"] >= 100]
        grouped["Strike Rate"] = grouped.apply(lambda row: safe_divide(row["Runs"] * 100, row["Balls"]), axis=1)
        return grouped.sort_values("Strike Rate", ascending=False).head(10)
    if stat == "sixes":
        result = df[df["batsman_runs"] == 6].groupby("batsman").size().reset_index(name="Sixes")
        return result.sort_values("Sixes", ascending=False).head(10)
    if stat == "fours":
        result = df[df["batsman_runs"] == 4].groupby("batsman").size().reset_index(name="Fours")
        return result.sort_values("Fours", ascending=False).head(10)
    result = df.groupby("batsman")["batsman_runs"].sum().reset_index(name="Runs")
    return result.sort_values("Runs", ascending=False).head(10)


def bowling_table(df, stat):
    """Build the top bowling table for the selected metric."""
    if stat == "economy":
        legal = df[df["wide_runs"] == 0]
        grouped = legal.groupby("bowler").agg(Runs=("total_runs", "sum"), Balls=("ball", "count")).reset_index()
        grouped = grouped[grouped["Balls"] >= 120]
        grouped["Economy"] = grouped.apply(lambda row: safe_divide(row["Runs"], row["Balls"] / 6), axis=1)
        return grouped.sort_values("Economy").head(10)
    excluded = ["run out", "retired hurt", "obstructing the field"]
    wickets = df[(df["player_dismissed"] != "") & (~df["dismissal_kind"].isin(excluded))]
    return wickets.groupby("bowler").size().sort_values(ascending=False).head(10).reset_index(name="Wickets")


batting_tab, bowling_tab = st.tabs(["Batting", "Bowling"])

with batting_tab:
    stat = st.radio("Batting Metric", ["runs", "sixes", "fours", "strike rate"], horizontal=True)
    if stat == "strike rate":
        fig = strike_rate_chart(deliveries_df)
    else:
        fig = top_batsmen_chart(deliveries_df, stat=stat)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(batting_table(deliveries_df, stat), use_container_width=True, hide_index=True)

with bowling_tab:
    stat = st.radio("Bowling Metric", ["wickets", "economy"], horizontal=True)
    fig = economy_rate_chart(deliveries_df) if stat == "economy" else top_bowlers_chart(deliveries_df)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(bowling_table(deliveries_df, stat), use_container_width=True, hide_index=True)
