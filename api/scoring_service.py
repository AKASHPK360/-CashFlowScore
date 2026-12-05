import pandas as pd
from xgboost import XGBClassifier

# Load XGBoost model
model = XGBClassifier()
model.load_model("model/xgb_model.json")

FEATURE_ORDER = [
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
    "loan_default_history"
]

def score_business(feature_dict):
    try:
        # Create DataFrame
        df = pd.DataFrame([feature_dict])

        # Ensure all columns exist
        for col in FEATURE_ORDER:
            if col not in df.columns:
                df[col] = 0

        # Reorder columns
        df = df.reindex(columns=FEATURE_ORDER)

        # Predict
        probability = float(model.predict_proba(df)[0][1])
        prediction = int(model.predict(df)[0])

        # Convert probability to score (0-100)
        score = int(probability * 100)

        # Generate top reasons
        top_reasons = []

        if feature_dict["business_age_years"] < 3:
            top_reasons.append("Business is relatively new")

        if feature_dict["gst_filing_regularity"] < 90:
            top_reasons.append("GST filing regularity is low")

        if feature_dict["bounce_frequency"] > 3:
            top_reasons.append("High cheque bounce frequency")

        if feature_dict["avg_monthly_balance"] < 200000:
            top_reasons.append("Low average monthly balance")

        if feature_dict["income_stability"] < 70:
            top_reasons.append("Income stability is low")

        if feature_dict["loan_default_history"] == 1:
            top_reasons.append("Previous loan default found")

        if not top_reasons:
            top_reasons.append("Business profile looks healthy")

        return {
            "score": score,
            "prediction": prediction,
            "probability": round(probability, 4),
            "top_reasons": top_reasons
        }

    except Exception as e:
        return {
            "error": str(e)
        }