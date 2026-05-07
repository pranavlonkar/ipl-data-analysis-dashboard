import joblib
import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, OrdinalEncoder

from src.config import (
    ENCODER_PATH,
    MODEL_DIR,
    MODEL_FEATURES,
    MODEL_PATH,
    RANDOM_STATE,
    TARGET_COL,
)
from src.data_preprocessing import clean_matches
from src.utils import load_matches


DROP_COLUMNS = [
    "id",
    "date",
    "dl_applied",
    "result",
    "player_of_match",
    "umpire1",
    "umpire2",
    "win_by_runs",
    "win_by_wickets",
]


def train_model():
    """Train and persist the IPL winner prediction model."""
    try:
        MODEL_DIR.mkdir(exist_ok=True)
        df = clean_matches(load_matches())
        df = df.drop(columns=[col for col in DROP_COLUMNS if col in df.columns])
        train_df = df[MODEL_FEATURES + [TARGET_COL]].dropna().copy()

        feature_encoder = OrdinalEncoder(
            handle_unknown="use_encoded_value",
            unknown_value=-1,
        )
        label_encoder = LabelEncoder()

        x_encoded = feature_encoder.fit_transform(train_df[MODEL_FEATURES])
        y_encoded = label_encoder.fit_transform(train_df[TARGET_COL])
        x_train, x_test, y_train, y_test = train_test_split(
            x_encoded,
            y_encoded,
            test_size=0.2,
            random_state=RANDOM_STATE,
            stratify=y_encoded,
        )

        model = RandomForestClassifier(
            n_estimators=100,
            random_state=RANDOM_STATE,
            n_jobs=-1,
        )
        model.fit(x_train, y_train)
        accuracy = accuracy_score(y_test, model.predict(x_test))

        joblib.dump(model, MODEL_PATH)
        joblib.dump(
            {"feature_encoder": feature_encoder, "label_encoder": label_encoder},
            ENCODER_PATH,
        )
        print(f"Winner model trained successfully. Accuracy: {accuracy:.3f}")
    except Exception as exc:
        st.error(f"Unable to train winner prediction model: {exc}")
        raise


@st.cache_resource
def load_model():
    """Load the persisted winner prediction model and encoders."""
    try:
        model = joblib.load(MODEL_PATH)
        encoder_dict = joblib.load(ENCODER_PATH)
        return model, encoder_dict
    except Exception as exc:
        st.error(f"Unable to load model artifacts: {exc}")
        raise
