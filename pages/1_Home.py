import plotly.express as px
import streamlit as st

from src.charts import win_distribution_chart, wins_by_season_chart
from src.config import CHART_COLORS, PLOTLY_LAYOUT
from src.utils import get_seasons, get_teams, inject_css, load_matches


st.set_page_config(page_title="IPL Home", page_icon="🏏", layout="wide")
inject_css()


def metric_card(value, label):
    """Render a compact custom metric card."""
    st.markdown(
        f'<div class="metric-card"><div class="value">{value}</div><div class="label">{label}</div></div>',
        unsafe_allow_html=True,
    )


matches_df = load_matches()
teams = get_teams(matches_df)
seasons = get_seasons(matches_df)

st.title("Home")
col1, col2, col3, col4 = st.columns(4)
with col1:
    metric_card(f"{len(matches_df):,}", "Matches")
with col2:
    metric_card(len(teams), "Teams")
with col3:
    metric_card(len(seasons), "Seasons")
with col4:
    metric_card(matches_df["venue"].nunique() if not matches_df.empty else 0, "Venues")

left, right = st.columns(2)
with left:
    st.subheader("Matches by Season")
    st.plotly_chart(wins_by_season_chart(matches_df), use_container_width=True)
with right:
    st.subheader("Win Distribution")
    st.plotly_chart(win_distribution_chart(matches_df), use_container_width=True)

if not matches_df.empty:
    wins = matches_df["winner"].value_counts().head(10).reset_index()
    wins.columns = ["Team", "Wins"]
    fig = px.bar(wins, x="Wins", y="Team", orientation="h", color_discrete_sequence=[CHART_COLORS[0]])
    fig.update_yaxes(categoryorder="total ascending")
    fig.update_layout(**PLOTLY_LAYOUT)
    st.subheader("Most Successful Teams")
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        toss = matches_df["toss_decision"].value_counts().reset_index()
        toss.columns = ["Decision", "Count"]
        toss_fig = px.pie(toss, names="Decision", values="Count", color_discrete_sequence=CHART_COLORS)
        toss_fig.update_layout(**PLOTLY_LAYOUT)
        st.subheader("Toss Decisions")
        st.plotly_chart(toss_fig, use_container_width=True)
    with c2:
        result_type = matches_df.assign(
            Result=matches_df["win_by_runs"].gt(0).map({True: "Batting First", False: "Chasing"})
        )
        result = result_type["Result"].value_counts().reset_index()
        result.columns = ["Win Type", "Matches"]
        result_fig = px.bar(result, x="Win Type", y="Matches", color="Win Type", color_discrete_sequence=CHART_COLORS)
        result_fig.update_layout(**PLOTLY_LAYOUT)
        st.subheader("Batting First vs Chasing")
        st.plotly_chart(result_fig, use_container_width=True)
else:
    st.warning("No match data available.")
