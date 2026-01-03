import os
from app.services.health_insights import extract_clinical_signals
from app.services.openrouter_provider import OpenRouterProvider
from app.services.risk_engine import classify_risk
from app.safety.escalation import check_escalation
from app.safety.guardrails import enforce_safety


def analyze_patient_context(context: dict) -> dict:
    clinical_signals = extract_clinical_signals(context)

    provider_name = os.getenv("AI_PROVIDER", "openrouter")

    if provider_name == "openrouter":
        ai = OpenRouterProvider()
    else:
        raise RuntimeError("Unsupported AI_PROVIDER")

    reasoning = ai.analyze(clinical_signals)

    return {
        "clinical_signals": clinical_signals,
        "explanation": reasoning.get("explanation", ""),
        "confidence": reasoning.get("confidence", 0.5)
    }


def run_central_ai_pipeline(payload: dict) -> dict:
    ai_context = analyze_patient_context(payload)

    clinical_signals = ai_context["clinical_signals"]

    risk_level = classify_risk({
        "clinical_signals": clinical_signals,
        "days_post_discharge": payload.get("days_post_discharge")
    })

    escalation = check_escalation(
        risk_level=risk_level,
        clinical_signals=clinical_signals
    )

    safety_flags = enforce_safety({
        "risk_level": risk_level,
        "clinical_signals": clinical_signals,
        "escalation": escalation
    })

    return {
        "patient_id": payload.get("patient_id"),
        "risk_level": risk_level,
        "clinical_signals": clinical_signals,
        "ai_explanation": ai_context.get("explanation"),
        "confidence": ai_context.get("confidence"),
        "escalation": escalation,
        "safety_flags": safety_flags
    }
