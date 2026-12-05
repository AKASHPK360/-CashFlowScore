import math
import pandas as pd

from services.predictor import predict_score, MODEL_FEATURES

FINANCE_INPUTS = [
    "monthly_business_expenses",
    "existing_monthly_emi",
    "requested_loan_amount",
    "requested_tenure_months",
]


def _emi(principal, annual_rate, months):
    if principal <= 0 or months <= 0:
        return 0.0
    monthly_rate = annual_rate / 12 / 100
    if monthly_rate == 0:
        return principal / months
    factor = (1 + monthly_rate) ** months
    return principal * monthly_rate * factor / (factor - 1)


def _principal_for_emi(monthly_emi, annual_rate, months):
    if monthly_emi <= 0 or months <= 0:
        return 0.0
    monthly_rate = annual_rate / 12 / 100
    if monthly_rate == 0:
        return monthly_emi * months
    factor = (1 + monthly_rate) ** months
    return monthly_emi * (factor - 1) / (monthly_rate * factor)


def _decision(row, score):
    """Transparent demo policy. Tune with lender policy and real repayment data."""
    expenses = float(row["monthly_business_expenses"])
    existing_emi = float(row["existing_monthly_emi"])
    requested_amount = float(row["requested_loan_amount"])
    tenure = int(float(row["requested_tenure_months"]))

    if min(expenses, existing_emi, requested_amount) < 0:
        raise ValueError("Expenses, existing EMI and requested amount cannot be negative")
    if requested_amount <= 0:
        raise ValueError("requested_loan_amount must be greater than zero")
    if tenure < 1 or tenure > 84:
        raise ValueError("requested_tenure_months must be between 1 and 84")

    # Assumption for this prototype: UPI, bank and cash volumes are separate
    # monthly revenue channels. Confirm they do not overlap before live use.
    monthly_revenue = sum(float(row[k]) for k in (
        "monthly_upi_volume", "monthly_bank_volume", "monthly_cash_volume"
    ))
    operating_surplus = monthly_revenue - expenses - existing_emi
    available_new_emi = max(0.0, operating_surplus * 0.30)

    # Indicative demo pricing bands; not an offer or lender-approved rate.
    rate = 12.0 if score >= 80 else 15.0 if score >= 65 else 18.0
    requested_emi = _emi(requested_amount, rate, tenure)
    affordable_principal = _principal_for_emi(available_new_emi, rate, tenure)
    recommended_amount = min(requested_amount, affordable_principal)
    recommended_amount = max(0.0, math.floor(recommended_amount / 1000) * 1000)

    reasons = []
    if score < 50:
        status = "NOT_ELIGIBLE"
        recommended_amount = 0.0
        reasons.append("Model score is below the prototype eligibility threshold of 50.")
    elif operating_surplus <= 0 or available_new_emi <= 0:
        status = "NOT_ELIGIBLE"
        recommended_amount = 0.0
        reasons.append("Estimated monthly cash surplus does not support a new EMI.")
    elif score < 65:
        status = "REVIEW_REQUIRED"
        reasons.append("Score is in the manual-review band (50-64).")
    elif requested_emi <= available_new_emi:
        status = "ELIGIBLE"
        recommended_amount = requested_amount
        reasons.append("Requested EMI is within the prototype affordability limit.")
    elif recommended_amount >= 1000:
        status = "REVIEW_REQUIRED"
        reasons.append("Requested amount exceeds estimated affordability; a lower amount is suggested.")
    else:
        status = "NOT_ELIGIBLE"
        recommended_amount = 0.0
        reasons.append("Affordable loan amount is below the prototype minimum of ₹1,000.")

    if int(float(row["loan_default_history"])) == 1:
        if status == "ELIGIBLE":
            status = "REVIEW_REQUIRED"
        reasons.append("Previous loan-default indicator requires manual verification.")
    if float(row["bounce_frequency"]) > 3:
        reasons.append("Elevated cheque-bounce frequency should be reviewed.")
    if float(row["gst_filing_regularity"]) < 90:
        reasons.append("GST filing regularity is below 90%.")

    # For review/eligible cases, calculate EMI on the recommended amount.
    final_emi = _emi(recommended_amount, rate, tenure) if recommended_amount else 0.0
    if not reasons:
        reasons.append("Profile and estimated affordability pass the prototype rules.")

    return {
        "monthly_revenue_proxy": round(monthly_revenue, 2),
        "estimated_monthly_surplus": round(operating_surplus, 2),
        "eligibility_status": status,
        "recommended_loan_amount": round(recommended_amount, 2),
        "recommended_tenure_months": tenure if recommended_amount else 0,
        "estimated_monthly_emi": round(final_emi, 2),
        "suggested_interest_rate": rate if recommended_amount else None,
        "requested_monthly_emi": round(requested_emi, 2),
        "decision_reason": " ".join(reasons),
    }


def score_excel(input_file, output_file):
    df = pd.read_excel(input_file)
    if "score_label" in df.columns:
        df = df.drop(columns=["score_label"])

    required = MODEL_FEATURES + FINANCE_INPUTS
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(
            "Input Excel is missing required columns: " + ", ".join(missing)
            + ". Use the F2 enhanced batch template."
        )
    if df.empty:
        raise ValueError("Input Excel contains no business records")

    score_values, confidence_values, positive_probabilities, decisions = [], [], [], []
    for index, row in df.iterrows():
        record = row.to_dict()
        score, probability, confidence = predict_score(record)
        score_values.append(score)
        confidence_values.append(round(confidence * 100, 2))
        positive_probabilities.append(round(probability * 100, 2))
        try:
            decisions.append(_decision(record, score))
        except Exception as exc:
            raise ValueError(f"Invalid financial inputs in Excel row {index + 2}: {exc}") from exc

    df["credit_score"] = score_values
    df["confidence"] = confidence_values
    df["positive_class_probability"] = positive_probabilities
    decision_df = pd.DataFrame(decisions, index=df.index)
    result = pd.concat([df, decision_df], axis=1)

    # Add an explicit methodology/limitations sheet for demo transparency.
    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        result.to_excel(writer, sheet_name="Scored Businesses", index=False)
        methodology = pd.DataFrame({
            "Item": [
                "Model target meaning", "Revenue assumption", "Affordability rule",
                "Score thresholds", "Interest-rate bands", "Validation limitation"
            ],
            "Description": [
                "Training generator labels class 1 when its synthetic rule score is >= 50; this is treated as the healthier-profile class.",
                "UPI + bank + cash monthly volumes are summed as separate channels. Confirm no overlap before real deployment.",
                "New EMI is capped at 30% of estimated monthly surplus after expenses and existing EMI.",
                "Below 50: not eligible; 50-64: manual review; 65+: eligible subject to affordability and default-history review.",
                "12% for score >=80; 15% for 65-79; 18% for 50-64. Indicative prototype assumptions only.",
                "Model and decision rules use synthetic data and have not been backtested against real repayment outcomes. Not a lending approval or rate offer."
            ]
        })
        methodology.to_excel(writer, sheet_name="Methodology & Limits", index=False)

    print(f"Saved {len(result)} scored businesses to: {output_file}")
    return result
