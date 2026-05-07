import pandas as pd

from src.config import MODEL_FEATURES
from src.train_model import load_model


def _fallback(team1, team2):
    """Return a neutral prediction fallback for recoverable model errors."""
    return {
        "predicted_winner": team1,
        "team1_prob": 0.5,
        "team2_prob": 0.5,
        "confidence": 0.5,
    }


def predict_winner(team1, team2, toss_winner, toss_decision, venue, city):
    """Predict the winner and selected-team probabilities for an IPL match."""
    try:
        model, encoder_dict = load_model()
        feature_encoder = encoder_dict["feature_encoder"]
        label_encoder = encoder_dict["label_encoder"]
        input_df = pd.DataFrame(
            [[team1, team2, toss_winner, toss_decision, venue, city]],
            columns=MODEL_FEATURES,
        )
        encoded = feature_encoder.transform(input_df)
        probabilities = model.predict_proba(encoded)[0]
        class_names = label_encoder.inverse_transform(model.classes_)
        prob_map = dict(zip(class_names, probabilities))
        team1_prob = float(prob_map.get(team1, 0.0))
        team2_prob = float(prob_map.get(team2, 0.0))
        selected_total = team1_prob + team2_prob

        if selected_total > 0:
            team1_prob /= selected_total
            team2_prob /= selected_total
        else:
            return _fallback(team1, team2)

        predicted_winner = team1 if team1_prob >= team2_prob else team2
        confidence = max(team1_prob, team2_prob)
        return {
            "predicted_winner": predicted_winner,
            "team1_prob": team1_prob,
            "team2_prob": team2_prob,
            "confidence": confidence,
        }
    except Exception:
        return _fallback(team1, team2)
