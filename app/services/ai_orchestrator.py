# app/services/ai_orchestrator.py

from typing import Any, Dict

from app.services.health_insights import extract_clinical_signals
from app.services.azure_provider import AzureProvider
from app.services.openrouter_provider import OpenRouterProvider
from app.services.risk_engine import classify_risk
from app.safety.escalation import check_escalation
from app.safety.guardrails import enforce_safety
from app.services.config import get_settings

settings = get_settings()


def analyze_patient_context(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Step 1: Extract clinical signals and call the AI provider
    for explanation + confidence.
    """
    # 1) Extract structured clinical signals
    clinical_signals = extract_clinical_signals(context)

    # 2) Try Azure first
    try:
        if settings.USE_AZURE:
            azure = AzureProvider()
            reasoning = azure.analyze(clinical_signals)
        else:
            raise RuntimeError("Azure disabled by config")
    except Exception as e:
        print("Azure provider failed, falling back to OpenRouter:", e)
        if settings.USE_OPENROUTER_FALLBACK and settings.OPENROUTER_API_KEY:
            ai = OpenRouterProvider()
            reasoning = ai.analyze(clinical_signals)
        else:
            # Safe minimal fallback
            reasoning = {
                "explanation": (
                    "I could not reach the main AI service. "
                    "Based on your information, please monitor your symptoms "
                    "and contact a clinician or emergency services if they worsen."
                ),
                "confidence": 0.3,
            }

    return {
        "clinical_signals": clinical_signals,
        "explanation": reasoning.get("explanation", ""),
        "confidence": reasoning.get("confidence", 0.5),
    }


def run_central_ai_pipeline(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Full central AI pipeline:
    - analyze clinical context
    - classify risk
    - decide escalation
    - enforce safety flags
    """
    # 1) AI reasoning over patient context
    ai_context = analyze_patient_context(payload)
    clinical_signals = ai_context["clinical_signals"]

    # 2) Risk classification
    risk_level = classify_risk(
        {
            "clinical_signals": clinical_signals,
            "days_post_discharge": payload.get("days_post_discharge"),
        }
    )

    # 3) Escalation logic (when to notify doctor / emergency)
    escalation = check_escalation(
        risk_level=risk_level,
        clinical_signals=clinical_signals,
    )

    # 4) Safety guardrails (hard constraints, disclaimers, etc.)
    safety_flags = enforce_safety(
        {
            "risk_level": risk_level,
            "clinical_signals": clinical_signals,
            "escalation": escalation,
        }
    )

    # 5) Final structured output for your app/backend
    return {
        "patient_id": payload.get("patient_id"),
        "risk_level": risk_level,
        "clinical_signals": clinical_signals,
        "ai_explanation": ai_context.get("explanation"),
        "confidence": ai_context.get("confidence"),
        "escalation": escalation,
        "safety_flags": safety_flags,
    }
