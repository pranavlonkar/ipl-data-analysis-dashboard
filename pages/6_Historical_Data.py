import streamlit as st

from src.utils import get_seasons, get_teams, get_venues, inject_css, load_matches


st.set_page_config(page_title="Historical Data", page_icon="🏏", layout="wide")
inject_css()

matches_df = load_matches()
seasons = get_seasons(matches_df)
teams = get_teams(matches_df)
venues = get_venues(matches_df)

st.title("Historical Data")

filtered = matches_df.copy()
col1, col2, col3 = st.columns(3)
with col1:
    season_filter = st.multiselect("Season", seasons, default=seasons)
with col2:
    team_filter = st.selectbox("Team", ["All Teams"] + teams)
with col3:
    venue_filter = st.selectbox("Venue", ["All Venues"] + venues)

if season_filter:
    filtered = filtered[filtered["season"].isin(season_filter)]
if team_filter != "All Teams":
    filtered = filtered[(filtered["team1"] == team_filter) | (filtered["team2"] == team_filter)]
if venue_filter != "All Venues":
    filtered = filtered[filtered["venue"] == venue_filter]

metric_cols = st.columns(4)
with metric_cols[0]:
    st.metric("Matches", f"{len(filtered):,}")
with metric_cols[1]:
    st.metric("Teams", filtered["winner"].nunique() if not filtered.empty else 0)
with metric_cols[2]:
    st.metric("Cities", filtered["city"].nunique() if not filtered.empty else 0)
with metric_cols[3]:
    st.metric("Venues", filtered["venue"].nunique() if not filtered.empty else 0)

rows_per_page = st.slider("Rows per page", min_value=10, max_value=100, value=25, step=5)
total_pages = max(1, (len(filtered) + rows_per_page - 1) // rows_per_page)
page = st.number_input("Page", min_value=1, max_value=total_pages, value=1)
start = (page - 1) * rows_per_page
end = start + rows_per_page

st.dataframe(filtered.iloc[start:end], use_container_width=True, hide_index=True)
st.download_button(
    "Download Filtered CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="ipl_filtered_matches.csv",
    mime="text/csv",
)
st.caption(f"Showing rows {start + 1 if len(filtered) else 0}-{min(end, len(filtered))} of {len(filtered)}")
