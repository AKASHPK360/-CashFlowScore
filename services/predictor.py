import pandas as pd
from api.scoring_service import model

# Keep this list in exactly the same order as model training.
MODEL_FEATURES = [
    "business_age_years",
    "monthly_upi_volume",
    "monthly_bank_volume",
    "monthly_cash_volume",
    "gst_filing_regularity",
    "gst_turnover",
    "bounce_frequency",
    "avg_monthly_balance",
    "income_stability",
    "seasonality_score",
    "loan_default_history",
]


def predict_score(features):
    """Return a 0-100 healthy-profile score and P(class 1).

    The training generator defines class 1 as score_label >= 50 (healthier
    synthetic profile). This is a prototype score, not a validated credit rating.
    """
    missing = [name for name in MODEL_FEATURES if name not in features]
    if missing:
        raise ValueError(f"Missing model features: {missing}")

    row = {name: features[name] for name in MODEL_FEATURES}
    df = pd.DataFrame([row], columns=MODEL_FEATURES)
    df = df.apply(pd.to_numeric, errors="raise")
    if df.isna().any().any():
        raise ValueError("Model features cannot contain blank values")

    probabilities = model.predict_proba(df)[0]
    classes = list(model.classes_)
    if 1 not in classes:
        raise ValueError(f"Expected trained class 1; model classes are {classes}")
    positive_probability = float(probabilities[classes.index(1)])
    confidence = float(max(probabilities))
    score = round(positive_probability * 100)
    return score, positive_probability, confidence
