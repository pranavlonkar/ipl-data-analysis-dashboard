from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
MATCHES_PATH = DATA_DIR / "matches.csv"
DELIVERIES_PATH = DATA_DIR / "deliveries.csv"
CLEANED_PATH = DATA_DIR / "cleaned_ipl_data.csv"
MODEL_PATH = MODEL_DIR / "winner_model.pkl"
ENCODER_PATH = MODEL_DIR / "encoder.pkl"
MODEL_FEATURES = ["team1", "team2", "toss_winner", "toss_decision", "venue", "city"]
TARGET_COL = "winner"
RANDOM_STATE = 42
TOSS_DECISIONS = ["bat", "field"]
IPL_TEAMS = [
    "Mumbai Indians",
    "Chennai Super Kings",
    "Royal Challengers Bangalore",
    "Kolkata Knight Riders",
    "Delhi Capitals",
    "Sunrisers Hyderabad",
    "Rajasthan Royals",
    "Kings XI Punjab",
    "Deccan Chargers",
    "Pune Warriors",
    "Kochi Tuskers Kerala",
    "Rising Pune Supergiant",
    "Gujarat Lions",
    "Delhi Daredevils",
]
PLOTLY_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#E6EDF3"),
    margin=dict(t=40, b=40, l=20, r=20),
)
CHART_COLORS = [
    "#F4A261",
    "#E76F51",
    "#2A9D8F",
    "#264653",
    "#E9C46A",
    "#457B9D",
    "#A8DADC",
    "#F1FAEE",
    "#E63946",
    "#06D6A0",
]
