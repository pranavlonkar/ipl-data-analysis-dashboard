import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import CHART_COLORS, PLOTLY_LAYOUT
from src.utils import safe_divide


def _empty_figure(message="No data available"):
    """Return a styled empty Plotly figure with an annotation."""
    fig = go.Figure()
    fig.add_annotation(text=message, x=0.5, y=0.5, showarrow=False, font=dict(size=18))
    fig.update_layout(**PLOTLY_LAYOUT)
    return fig


def _style(fig):
    """Apply the shared Plotly dashboard layout."""
    fig.update_layout(**PLOTLY_LAYOUT)
    return fig


def wins_by_season_chart(df):
    """Show total decided matches by IPL season."""
    if df.empty:
        return _empty_figure()
    counts = df.groupby("season").size().reset_index(name="Matches")
    fig = px.bar(counts, x="season", y="Matches", color_discrete_sequence=[CHART_COLORS[0]])
    fig.update_xaxes(type="category", title="Season")
    fig.update_yaxes(title="Matches")
    return _style(fig)


def win_distribution_chart(df):
    """Show winner distribution across teams."""
    if df.empty:
        return _empty_figure()
    counts = df["winner"].value_counts().reset_index()
    counts.columns = ["Team", "Wins"]
    fig = px.pie(counts, names="Team", values="Wins", color_discrete_sequence=CHART_COLORS)
    return _style(fig)


def head_to_head_chart(df, team1, team2):
    """Show head-to-head wins between two selected teams."""
    if df.empty or team1 == team2:
        return _empty_figure()
    h2h = df[
        ((df["team1"] == team1) & (df["team2"] == team2))
        | ((df["team1"] == team2) & (df["team2"] == team1))
    ]
    if h2h.empty:
        return _empty_figure()
    counts = h2h["winner"].value_counts().reindex([team1, team2], fill_value=0).reset_index()
    counts.columns = ["Team", "Wins"]
    fig = px.bar(counts, x="Team", y="Wins", color="Team", color_discrete_sequence=CHART_COLORS)
    return _style(fig)


def toss_impact_chart(df, team):
    """Show how often a team wins after winning or losing the toss."""
    if df.empty:
        return _empty_figure()
    team_df = df[(df["team1"] == team) | (df["team2"] == team)].copy()
    if team_df.empty:
        return _empty_figure()
    team_df["Toss Result"] = team_df["toss_winner"].eq(team).map({True: "Won Toss", False: "Lost Toss"})
    grouped = team_df.groupby("Toss Result")["winner"].apply(lambda s: (s == team).sum()).reset_index()
    grouped.columns = ["Toss Result", "Wins"]
    fig = px.bar(grouped, x="Toss Result", y="Wins", color="Toss Result", color_discrete_sequence=CHART_COLORS)
    return _style(fig)


def toss_decision_chart(df, team):
    """Show toss decisions made by a selected team."""
    if df.empty:
        return _empty_figure()
    toss_df = df[df["toss_winner"] == team]
    if toss_df.empty:
        return _empty_figure()
    counts = toss_df["toss_decision"].value_counts().reset_index()
    counts.columns = ["Decision", "Count"]
    fig = px.pie(counts, names="Decision", values="Count", color_discrete_sequence=CHART_COLORS)
    return _style(fig)


def venue_performance_chart(df, team):
    """Show a selected team's best venues by wins."""
    if df.empty:
        return _empty_figure()
    team_df = df[((df["team1"] == team) | (df["team2"] == team)) & (df["winner"] == team)]
    if team_df.empty:
        return _empty_figure()
    counts = team_df["venue"].value_counts().head(10).reset_index()
    counts.columns = ["Venue", "Wins"]
    fig = px.bar(counts, x="Wins", y="Venue", orientation="h", color_discrete_sequence=[CHART_COLORS[2]])
    fig.update_yaxes(categoryorder="total ascending")
    return _style(fig)


def wins_per_season_line(df, team):
    """Show a selected team's wins by season."""
    if df.empty:
        return _empty_figure()
    team_df = df[df["winner"] == team]
    if team_df.empty:
        return _empty_figure()
    counts = team_df.groupby("season").size().reset_index(name="Wins")
    fig = px.line(counts, x="season", y="Wins", markers=True, color_discrete_sequence=[CHART_COLORS[0]])
    fig.update_xaxes(type="category", title="Season")
    return _style(fig)


def top_batsmen_chart(deliveries_df, stat="runs", top_n=10):
    """Show top batsmen by runs, sixes, or fours."""
    if deliveries_df.empty:
        return _empty_figure()
    if stat == "sixes":
        data = deliveries_df[deliveries_df["batsman_runs"] == 6].groupby("batsman").size()
        label = "Sixes"
    elif stat == "fours":
        data = deliveries_df[deliveries_df["batsman_runs"] == 4].groupby("batsman").size()
        label = "Fours"
    else:
        data = deliveries_df.groupby("batsman")["batsman_runs"].sum()
        label = "Runs"
    chart_df = data.sort_values(ascending=False).head(top_n).reset_index()
    chart_df.columns = ["Batsman", label]
    if chart_df.empty:
        return _empty_figure()
    fig = px.bar(chart_df, x=label, y="Batsman", orientation="h", color_discrete_sequence=[CHART_COLORS[0]])
    fig.update_yaxes(categoryorder="total ascending")
    return _style(fig)


def strike_rate_chart(deliveries_df, top_n=10):
    """Show top batsmen by strike rate with a minimum ball filter."""
    if deliveries_df.empty:
        return _empty_figure()
    legal = deliveries_df[deliveries_df["wide_runs"] == 0]
    grouped = legal.groupby("batsman").agg(Runs=("batsman_runs", "sum"), Balls=("ball", "count")).reset_index()
    grouped = grouped[grouped["Balls"] >= 100]
    grouped["Strike Rate"] = grouped.apply(lambda r: safe_divide(r["Runs"] * 100, r["Balls"]), axis=1)
    chart_df = grouped.sort_values("Strike Rate", ascending=False).head(top_n)
    if chart_df.empty:
        return _empty_figure()
    fig = px.bar(chart_df, x="Strike Rate", y="batsman", orientation="h", color_discrete_sequence=[CHART_COLORS[1]])
    fig.update_yaxes(categoryorder="total ascending", title="Batsman")
    return _style(fig)


def top_bowlers_chart(deliveries_df, top_n=10):
    """Show top wicket-taking bowlers."""
    if deliveries_df.empty:
        return _empty_figure()
    excluded = ["run out", "retired hurt", "obstructing the field"]
    wickets = deliveries_df[
        (deliveries_df["player_dismissed"] != "") & (~deliveries_df["dismissal_kind"].isin(excluded))
    ]
    chart_df = wickets.groupby("bowler").size().sort_values(ascending=False).head(top_n).reset_index(name="Wickets")
    if chart_df.empty:
        return _empty_figure()
    fig = px.bar(chart_df, x="Wickets", y="bowler", orientation="h", color_discrete_sequence=[CHART_COLORS[2]])
    fig.update_yaxes(categoryorder="total ascending", title="Bowler")
    return _style(fig)


def economy_rate_chart(deliveries_df, top_n=10):
    """Show best economy rates among bowlers with at least 120 legal balls."""
    if deliveries_df.empty:
        return _empty_figure()
    legal = deliveries_df[deliveries_df["wide_runs"] == 0]
    grouped = legal.groupby("bowler").agg(Runs=("total_runs", "sum"), Balls=("ball", "count")).reset_index()
    grouped = grouped[grouped["Balls"] >= 120]
    grouped["Economy"] = grouped.apply(lambda r: safe_divide(r["Runs"], r["Balls"] / 6), axis=1)
    chart_df = grouped.sort_values("Economy").head(top_n)
    if chart_df.empty:
        return _empty_figure()
    fig = px.bar(chart_df, x="Economy", y="bowler", orientation="h", color_discrete_sequence=[CHART_COLORS[4]])
    fig.update_yaxes(categoryorder="total descending", title="Bowler")
    return _style(fig)
