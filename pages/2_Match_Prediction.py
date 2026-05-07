import plotly.express as px
import pandas as pd
import streamlit as st

from src.config import CHART_COLORS, PLOTLY_LAYOUT, TOSS_DECISIONS
from src.predict import predict_winner
from src.utils import format_pct, get_cities, get_teams, get_venues, inject_css, load_matches


st.set_page_config(page_title="Match Prediction", page_icon="🏏", layout="wide")
inject_css()

matches_df = load_matches()
teams = get_teams(matches_df)
venues = get_venues(matches_df)
cities = get_cities(matches_df)

st.title("Match Prediction")

col1, col2 = st.columns(2)
with col1:
    team1 = st.selectbox("Team 1", teams, index=0 if teams else None)
with col2:
    team2_options = [team for team in teams if team != team1]
    team2 = st.selectbox("Team 2", team2_options, index=0 if team2_options else None)

col3, col4, col5 = st.columns(3)
with col3:
    toss_winner = st.selectbox("Toss Winner", [team1, team2] if team1 and team2 else [])
with col4:
    toss_decision = st.selectbox("Toss Decision", TOSS_DECISIONS)
with col5:
    city = st.selectbox("City", cities, index=0 if cities else None)

venue = st.selectbox("Venue", venues, index=0 if venues else None)

if st.button("Predict Winner", type="primary", disabled=not all([team1, team2, venue, city])):
    result = predict_winner(team1, team2, toss_winner, toss_decision, venue, city)
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="value">{result["predicted_winner"]}</div>
            <div class="label">Predicted Winner</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.metric("Confidence", format_pct(result["confidence"] * 100))
    st.progress(result["confidence"])

    probs = pd.DataFrame(
        {"Team": [team1, team2], "Probability": [result["team1_prob"] * 100, result["team2_prob"] * 100]}
    )
    fig = px.bar(probs, x="Team", y="Probability", color="Team", color_discrete_sequence=CHART_COLORS)
    fig.update_layout(**PLOTLY_LAYOUT)
    fig.update_yaxes(range=[0, 100], title="Win Probability (%)")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Select match conditions and press Predict Winner.")
