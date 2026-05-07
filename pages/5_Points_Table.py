import plotly.express as px
import streamlit as st

from src.config import CHART_COLORS, PLOTLY_LAYOUT
from src.points_table import calculate_points_table
from src.utils import get_seasons, inject_css, load_matches


st.set_page_config(page_title="Points Table", page_icon="🏏", layout="wide")
inject_css()

matches_df = load_matches()
seasons = get_seasons(matches_df)

st.title("Points Table")

if not seasons:
    st.warning("No season data available.")
    st.stop()

season = st.selectbox("Select Season", seasons, index=len(seasons) - 1)
table = calculate_points_table(matches_df, season)

if not table.empty:
    top = table.head(3)
    cols = st.columns(3)
    for idx, col in enumerate(cols):
        if idx < len(top):
            row = top.iloc[idx]
            with col:
                st.markdown(
                    f'<div class="metric-card"><div class="value">{row["Team"]}</div><div class="label">{row["Points"]} Points</div></div>',
                    unsafe_allow_html=True,
                )

    st.dataframe(table, use_container_width=True, hide_index=True)
    fig = px.bar(table, x="Team", y="Points", color="Team", color_discrete_sequence=CHART_COLORS)
    fig.update_layout(**PLOTLY_LAYOUT)
    fig.update_xaxes(tickangle=35)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No matches found for the selected season.")
