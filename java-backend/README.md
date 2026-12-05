# CashFlowScore Java Scoring Service

See `../PLATFORM_README.md` for the full Docker, PostgreSQL/Hibernate, Kafka and AI starter instructions.

Run locally after starting PostgreSQL and Kafka:

```bash
mvn clean package
mvn spring-boot:run
```

Health: `GET http://localhost:8080/api/health`
Score: `POST http://localhost:8080/api/score`

## Spring AI explanation endpoint

The Java service includes Spring AI with the OpenAI chat model.

- Configure `OPENAI_API_KEY` to enable live AI-generated explanations.
- Optional: set `OPENAI_MODEL` (default `gpt-4o-mini`).
- Without a key, `/api/ai/explain` uses a deterministic fallback.
- `CASHFLOWSCORE_AI_ENABLED=false` disables live model calls.

Example:

```bash
curl -X POST http://localhost:8080/api/ai/explain \\
  -H "Content-Type: application/json" \\
  -d '{
    "creditScore": 61,
    "positiveClassProbability": 60.5,
    "eligibilityStatus": "REVIEW_REQUIRED",
    "decisionReason": "Score is in the manual-review band (50-64).",
    "financialInputs": {"monthly_surplus": 115000},
    "modelFeatureValues": {"gst_filing_regularity": 95, "bounce_frequency": 1}
  }'
```

Spring AI only explains the supplied output. It does not calculate or change credit scores, eligibility, affordability, or loan recommendations. This project uses synthetic data and is not validated for real lending decisions.
