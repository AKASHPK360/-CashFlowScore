package com.cashflowscore.service;

import org.springframework.stereotype.Service;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
public class DecisionService {
    public Map<String, Object> decide(Map<String, Double> f, int score) {
        double expenses = required(f, "monthly_business_expenses");
        double existingEmi = required(f, "existing_monthly_emi");
        double requested = required(f, "requested_loan_amount");
        double tenureValue = required(f, "requested_tenure_months");
        int tenure = (int) tenureValue;
        if (expenses < 0 || existingEmi < 0 || requested < 0)
            throw new IllegalArgumentException("Expenses, existing EMI and requested amount cannot be negative");
        if (requested <= 0) throw new IllegalArgumentException("requested_loan_amount must be greater than zero");
        if (tenureValue != tenure || tenure < 1 || tenure > 84)
            throw new IllegalArgumentException("requested_tenure_months must be an integer between 1 and 84");

        double revenue = required(f, "monthly_upi_volume") + required(f, "monthly_bank_volume") + required(f, "monthly_cash_volume");
        double surplus = revenue - expenses - existingEmi;
        double availableEmi = Math.max(0, surplus * 0.30);
        double rate = score >= 80 ? 12.0 : score >= 65 ? 15.0 : 18.0;
        double requestedEmi = emi(requested, rate, tenure);
        double affordablePrincipal = principalForEmi(availableEmi, rate, tenure);
        double recommended = Math.max(0, Math.floor(Math.min(requested, affordablePrincipal) / 1000) * 1000);
        String status;
        List<String> reasons = new ArrayList<>();

        if (score < 50) {
            status = "NOT_ELIGIBLE"; recommended = 0;
            reasons.add("Model score is below the prototype eligibility threshold of 50.");
        } else if (surplus <= 0 || availableEmi <= 0) {
            status = "NOT_ELIGIBLE"; recommended = 0;
            reasons.add("Estimated monthly cash surplus does not support a new EMI.");
        } else if (score < 65) {
            status = "REVIEW_REQUIRED";
            reasons.add("Score is in the manual-review band (50-64).");
        } else if (requestedEmi <= availableEmi) {
            status = "ELIGIBLE"; recommended = requested;
            reasons.add("Requested EMI is within the prototype affordability limit.");
        } else if (recommended >= 1000) {
            status = "REVIEW_REQUIRED";
            reasons.add("Requested amount exceeds estimated affordability; a lower amount is suggested.");
        } else {
            status = "NOT_ELIGIBLE"; recommended = 0;
            reasons.add("Affordable loan amount is below the prototype minimum of ₹1,000.");
        }
        if ((int) required(f, "loan_default_history") == 1) {
            if ("ELIGIBLE".equals(status)) status = "REVIEW_REQUIRED";
            reasons.add("Previous loan-default indicator requires manual verification.");
        }
        if (required(f, "bounce_frequency") > 3) reasons.add("Elevated cheque-bounce frequency should be reviewed.");
        if (required(f, "gst_filing_regularity") < 90) reasons.add("GST filing regularity is below 90%.");

        double finalEmi = recommended > 0 ? emi(recommended, rate, tenure) : 0;
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("monthly_revenue_proxy", round2(revenue));
        result.put("estimated_monthly_surplus", round2(surplus));
        result.put("eligibility_status", status);
        result.put("recommended_loan_amount", round2(recommended));
        result.put("recommended_tenure_months", recommended > 0 ? tenure : 0);
        result.put("estimated_monthly_emi", round2(finalEmi));
        result.put("suggested_interest_rate", recommended > 0 ? rate : null);
        result.put("requested_monthly_emi", round2(requestedEmi));
        result.put("decision_reason", String.join(" ", reasons));
        return result;
    }

    private static double required(Map<String, Double> f, String key) {
        Double v = f.get(key);
        if (v == null || !Double.isFinite(v)) throw new IllegalArgumentException("Missing or invalid input: " + key);
        return v;
    }
    private static double emi(double p, double annualRate, int months) {
        if (p <= 0 || months <= 0) return 0;
        double r = annualRate / 12 / 100;
        if (r == 0) return p / months;
        double factor = Math.pow(1 + r, months);
        return p * r * factor / (factor - 1);
    }
    private static double principalForEmi(double amount, double annualRate, int months) {
        if (amount <= 0 || months <= 0) return 0;
        double r = annualRate / 12 / 100;
        if (r == 0) return amount * months;
        double factor = Math.pow(1 + r, months);
        return amount * (factor - 1) / (r * factor);
    }
    private static double round2(double v) { return Math.round(v * 100.0) / 100.0; }
}
