# IPL Data Analysis & Winner Prediction Dashboard

A polished multi-page Streamlit dashboard for exploring historical IPL match data and predicting match winners with a Scikit-learn RandomForest model. The app uses the real Kaggle IPL dataset by `nowke9/ipldata` and includes match trends, team analysis, player stats, points tables, historical filters, and winner prediction.

## Prerequisites

- Python 3.11+
- Kaggle account (free)
- Kaggle API token for local setup or Streamlit Cloud secrets

## Kaggle API Token Setup

1. Go to https://www.kaggle.com/settings
2. Click **Create New Token**
3. Save the downloaded `kaggle.json` to:
   - Windows: `C:\Users\<username>\.kaggle\kaggle.json`
   - Mac/Linux: `~/.kaggle/kaggle.json`
4. Mac/Linux only:

```bash
chmod 600 ~/.kaggle/kaggle.json
```

## Installation

```bash
git clone <your-repo-url>
cd IPL-Data-Analysis-Project
bash setup.sh
streamlit run app.py
```

## Windows Installation

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py
python -m streamlit run app.py
```

## Streamlit Community Cloud Deployment

This project is deployment-ready for Streamlit Community Cloud. The Kaggle CSV files and trained model files are intentionally excluded from GitHub. On first cloud startup, the app downloads the dataset, preprocesses it, and trains the model.

1. Push this project to GitHub.
2. Open https://share.streamlit.io/
3. Click **Create app** or **New app**.
4. Select your GitHub repository.
5. Set the main file path to:

```text
app.py
```

6. In **Advanced settings**, select Python `3.11`.
7. In **Advanced settings**, add these secrets:

```toml
KAGGLE_USERNAME = "your_kaggle_username"
KAGGLE_KEY = "your_kaggle_api_key"
```

8. Deploy the app.

The first deployment can take a little longer because it downloads the IPL dataset and trains the model.

## First Run

The first app launch auto-downloads missing data when Kaggle credentials are available, preprocesses the dataset, and trains the ML model. This usually takes about 30 seconds and creates `data/cleaned_ipl_data.csv`, `models/winner_model.pkl`, and `models/encoder.pkl`.

## Features

- **Home:** summary metrics, season trends, win distribution, most successful teams, toss decisions, and win type analysis.
- **Match Prediction:** choose two teams, toss winner, toss decision, venue, and city to predict a likely winner.
- **Team Analysis:** season performance, head-to-head comparison, toss impact, toss decision profile, and venue performance.
- **Player Stats:** top batsmen by runs, fours, sixes, strike rate, plus bowlers by wickets and economy.
- **Points Table:** automatic season-level table with matches, wins, losses, points, and win percentage.
- **Historical Data:** filter match records by season, team, and venue with pagination and CSV export.

## ML Model

The target is `winner`. The app trains a `RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)` using:

- `team1`
- `team2`
- `toss_winner`
- `toss_decision`
- `venue`
- `city`

Categorical features are encoded with `OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)`, and the target is encoded with `LabelEncoder`. The train/test split uses `test_size=0.2`, `random_state=42`, and stratification.

## Folder Structure

```text
IPL-Data-Analysis-Project/
|-- app.py
|-- requirements.txt
|-- README.md
|-- runtime.txt
|-- .gitignore
|-- setup.sh
|-- .streamlit/
|   |-- config.toml
|   `-- secrets.example.toml
|-- scripts/
|   `-- download_data.py
|-- data/
|   |-- matches.csv
|   |-- deliveries.csv
|   `-- cleaned_ipl_data.csv
|-- models/
|   |-- winner_model.pkl
|   |-- encoder.pkl
|   `-- .gitkeep
|-- src/
|   |-- __init__.py
|   |-- config.py
|   |-- utils.py
|   |-- data_preprocessing.py
|   |-- train_model.py
|   |-- predict.py
|   |-- charts.py
|   `-- points_table.py
|-- pages/
|   |-- 1_Home.py
|   |-- 2_Match_Prediction.py
|   |-- 3_Team_Analysis.py
|   |-- 4_Player_Stats.py
|   |-- 5_Points_Table.py
|   `-- 6_Historical_Data.py
`-- assets/
    `-- .gitkeep
```

## Tech Stack

- Python 3.11
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- Plotly
- Joblib
- Kaggle CLI
- OpenPyXL

## License

MIT
