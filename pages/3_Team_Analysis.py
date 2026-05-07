import streamlit as st

from src.charts import (
    head_to_head_chart,
    toss_decision_chart,
    toss_impact_chart,
    venue_performance_chart,
    wins_per_season_line,
)
from src.utils import get_teams, inject_css, load_matches


st.set_page_config(page_title="Team Analysis", page_icon="🏏", layout="wide")
inject_css()

matches_df = load_matches()
teams = get_teams(matches_df)

st.title("Team Analysis")

if not teams:
    st.warning("No team data available.")
    st.stop()

team = st.selectbox("Select Team", teams)
tab1, tab2, tab3, tab4 = st.tabs(["Season Performance", "Head to Head", "Toss Analysis", "Venue Performance"])

with tab1:
    st.subheader(f"{team} Wins by Season")
    st.plotly_chart(wins_per_season_line(matches_df, team), use_container_width=True)

with tab2:
    opponent_options = [item for item in teams if item != team]
    opponent = st.selectbox("Select Opponent", opponent_options)
    st.plotly_chart(head_to_head_chart(matches_df, team, opponent), use_container_width=True)

with tab3:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Toss Impact")
        st.plotly_chart(toss_impact_chart(matches_df, team), use_container_width=True)
    with c2:
        st.subheader("Toss Decisions")
        st.plotly_chart(toss_decision_chart(matches_df, team), use_container_width=True)

with tab4:
    st.subheader("Venue Performance")
    st.plotly_chart(venue_performance_chart(matches_df, team), use_container_width=True)
