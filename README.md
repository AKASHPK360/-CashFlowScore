# CashFlowScore — F2 Credit Decision Engine Prototype

## Run locally

```bash
source venv/bin/activate
uvicorn api.main:app --reload --port 8001
```

Open `http://127.0.0.1:8001/docs`, then use `POST /score-batch` with an Excel file containing the 11 model features plus:

- `monthly_business_expenses`
- `existing_monthly_emi`
- `requested_loan_amount`
- `requested_tenure_months`

The batch output is `scored_output.xlsx`. It includes credit score, model confidence, positive-class probability, revenue/surplus estimates, eligibility status, recommended amount/tenure, estimated EMI, indicative interest rate and decision reason. A second sheet documents the demo assumptions and limitations.

## Important prototype assumptions

- The supplied training generator labels class `1` when its synthetic rule-based score is at least 50. The model score therefore represents the predicted probability of that synthetic healthier-profile class.
- The demo sums UPI, bank and cash monthly volumes as separate revenue channels. Verify that these inputs do not overlap; otherwise the revenue proxy will be overstated.
- The demo affordability policy caps a new EMI at 30% of estimated monthly surplus after expenses and existing EMI. The score bands and 12%/15%/18% interest rates are illustrative configurable assumptions, not lender policy.
- Training data is synthetic. The model and rules have not been backtested on real repayment outcomes. Outputs are prototype recommendations only, not actual loan approvals, credit offers or regulated underwriting decisions.
