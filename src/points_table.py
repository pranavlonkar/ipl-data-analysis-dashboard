import pandas as pd

from src.utils import safe_divide


def calculate_points_table(df, season):
    """Calculate a season points table from historical match results."""
    if df.empty:
        return pd.DataFrame(columns=["Team", "Matches", "Won", "Lost", "Points", "Win%"])

    season_df = df[df["season"] == season].copy()
    teams = sorted(pd.concat([season_df["team1"], season_df["team2"]]).dropna().unique())
    rows = []
    for team in teams:
        played = season_df[(season_df["team1"] == team) | (season_df["team2"] == team)]
        won = int((played["winner"] == team).sum())
        matches = int(len(played))
        lost = matches - won
        rows.append(
            {
                "Team": team,
                "Matches": matches,
                "Won": won,
                "Lost": lost,
                "Points": won * 2,
                "Win%": round(safe_divide(won * 100, matches), 1),
            }
        )

    table = pd.DataFrame(rows)
    if table.empty:
        return table
    return table.sort_values(["Points", "Won"], ascending=[False, False]).reset_index(drop=True)
