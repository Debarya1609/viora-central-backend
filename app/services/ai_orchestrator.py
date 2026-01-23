from typing import Any, Dict
from app.services.health_insights import extract_clinical_signals
from app.services.gemini_provider import GeminiProvider
from app.services.risk_engine import classify_risk
from app.safety.escalation import check_escalation
from app.safety.guardrails import enforce_safety
from app.services.config import get_settings

settings = get_settings()


def analyze_patient_context(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Step 1: Extract clinical signals from a general health question
    and call Gemini AI provider for explanation + confidence.
    """
    # 1) Extract structured clinical signals (question + optional symptoms/mood)
    clinical_signals = extract_clinical_signals(context)

    # 2) Call Gemini (primary provider)
    try:
        ai_provider = GeminiProvider()
        reasoning = ai_provider.analyze(clinical_signals)
    except Exception as e:
        print(f"Gemini provider error (central): {e}")
        # Safe fallback if Gemini fails
        reasoning = {
            "explanation": (
                "I’m having trouble reaching the AI service right now. "
                "This is general information only. Please monitor how you feel "
                "and contact a clinician or emergency services if your symptoms "
                "are severe, worsening, or worrying you."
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
    Full central AI pipeline for general health questions:
    - analyze question/context (Gemini)
    - classify risk (keyword-based / heuristic)
    - decide escalation
    - enforce safety flags and disclaimers
    """
    # 1) AI reasoning over question + optional context
    ai_context = analyze_patient_context(payload)
    clinical_signals = ai_context["clinical_signals"]

    # 2) Risk classification (can be simple keyword-based for now)
    risk_level = classify_risk(
        {
            "clinical_signals": clinical_signals,
            # days_post_discharge may be absent in generic mode; safe to pass through
            "days_post_discharge": payload.get("days_post_discharge"),
        }
    )

    # 3) Escalation logic (when to advise urgent care / doctor)
    escalation = check_escalation(
        risk_level=risk_level,
        clinical_signals=clinical_signals,
    )

    # 4) Safety guardrails (hard constraints, disclaimers, etc.)
    base_context = {
        "risk_level": risk_level,
        "clinical_signals": clinical_signals,
        "escalation": escalation,
    }
    safety_flags = enforce_safety(base_context)

    # 5) Final structured output for your app/backend
    return {
        "patient_id": payload.get("patient_id"),  # optional in generic mode
        "risk_level": risk_level,
        "clinical_signals": clinical_signals,
        "ai_explanation": ai_context.get("explanation"),
        "confidence": ai_context.get("confidence"),
        "escalation": escalation,
        "safety_flags": safety_flags or {},
        "disclaimer": (
            "This assistant provides general health information only and does not "
            "replace a consultation with a doctor or other healthcare professional."
        ),
    }
