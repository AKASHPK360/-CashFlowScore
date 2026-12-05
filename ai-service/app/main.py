import os
from typing import Any
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="CashFlowScore AI Insights", version="1.0.0")

class ExplainRequest(BaseModel):
    credit_score: int = Field(ge=0, le=100)
    positive_class_probability: float = Field(ge=0, le=100)
    eligibility_status: str
    decision_reason: str
    financial_inputs: dict[str, float] = {}
    model_feature_values: dict[str, float] = {}

@app.get('/health')
def health():
    return {"status": "healthy", "llm_configured": bool(os.getenv('LLM_API_KEY'))}

@app.post('/api/ai/explain')
async def explain(req: ExplainRequest):
    # The LLM is instructed to explain supplied facts only; it must not invent SHAP values.
    api_key = os.getenv('LLM_API_KEY')
    endpoint = os.getenv('LLM_BASE_URL', 'https://api.openai.com/v1/chat/completions')
    model = os.getenv('LLM_MODEL', 'gpt-4o-mini')
    facts = req.model_dump()
    if not api_key:
        return {
            "mode": "deterministic_fallback",
            "summary": f"The prototype produced a score of {req.credit_score}/100 and status {req.eligibility_status}.",
            "decision_reason": req.decision_reason,
            "limitations": ["LLM_API_KEY is not configured; no generative explanation was produced.", "This is not a validated credit decision."],
            "source_facts": facts
        }
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": "You explain prototype MSME credit-scoring outputs in plain language. Use only supplied facts. Do not claim causal feature importance or invent SHAP values. Do not approve/reject a real loan. Clearly state that human verification is required."},
            {"role": "user", "content": "Explain this scoring output with a short summary, observed strengths, items needing verification, and limitations. Data: " + str(facts)}
        ]
    }
    async with httpx.AsyncClient(timeout=35) as client:
        response = await client.post(endpoint, json=payload, headers={"Authorization": f"Bearer {api_key}"})
    if response.is_error:
        raise HTTPException(status_code=502, detail=f"LLM provider returned HTTP {response.status_code}")
    data = response.json()
    return {"mode": "llm", "model": model, "explanation": data["choices"][0]["message"]["content"], "source_facts": facts,
            "notice": "AI-generated explanation of prototype output; not a credit decision."}
