# CashFlowScore Platform Starter (Java + Kafka + Hibernate + AI + Docker)

This is an incremental development starter built around the existing Java/XGBoost scoring API. The existing Python training/data files are retained.

## Included in this version
- `java-backend`: Spring Boot scoring API, XGBoost4J inference, Spring Data JPA/Hibernate persistence to PostgreSQL, Kafka event publishing, and Spring AI-powered explanations.
- `ai-service`: Existing FastAPI explanation service remains available. The Java backend now also exposes a Spring AI explanation endpoint; it explains supplied scoring output only and never calculates or changes a score.
- `event-worker`: separate Kafka consumer service receiving `credit.score.generated` events. It currently logs events; plug in email/SMS later.
- `docker-compose.yml`: PostgreSQL, Kafka (KRaft), scoring API, AI service and event worker.

## Run locally with Docker
From this folder:

```bash
cp .env.example .env
# Optional: add OPENAI_API_KEY to enable Spring AI in the Java service. Do not commit .env.
docker compose up --build
```

Endpoints:
- Java health: `http://localhost:8080/api/health`
- Java scoring: `POST http://localhost:8080/api/score`
- AI health: `http://localhost:8000/health`
- Spring AI explanation: `POST http://localhost:8080/api/ai/explain`\n- Existing Python AI explanation: `POST http://localhost:8000/api/ai/explain`

The Java score endpoint now persists an audit row and publishes a Kafka event after scoring. Its response includes `application_id` when persistence succeeds. The worker logs the Kafka event.

## AI explanation example

```json
{
  "credit_score": 61,
  "positive_class_probability": 60.5,
  "eligibility_status": "REVIEW_REQUIRED",
  "decision_reason": "Score is in the manual-review band (50-64).",
  "financial_inputs": {"monthly_surplus": 115000},
  "model_feature_values": {"gst_filing_regularity": 95, "bounce_frequency": 1}
}
```

## Run Java without Docker
Start infrastructure first:

```bash
docker compose up -d postgres kafka
cd java-backend
mvn clean package
mvn spring-boot:run
```

For local execution, the Java defaults connect to PostgreSQL and Kafka on `localhost`.

## Important engineering notes
- This is a learning/prototype scaffold, not a production lending platform.
- The current synthetic model must not be used for real credit decisions. Human review and validated data/model governance are required.
- Kafka publishing and database persistence are not yet protected by the transactional outbox pattern. Add an outbox before production use.
- Hibernate `ddl-auto=update` is convenient for local learning; use Flyway/Liquibase migrations for shared/production environments.
- The Spring AI and Python AI explanation endpoints explain supplied output only. They are not substitutes for SHAP. Implement and validate SHAP separately if feature-level attribution is required. AI explanations must never determine or modify a lending decision.
- The Kafka worker currently logs events; implement notification delivery and retry/dead-letter handling before production use.
- Docker image/native XGBoost compatibility should be verified on the target platform. The compose setup is a starter and may need platform-specific adjustment on Apple Silicon/Linux.
- Change the development database password and secure Kafka/network access before any public deployment.
