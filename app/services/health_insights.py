from typing import Any, Dict, List


def extract_clinical_signals(user_input: Dict[str, Any]) -> Dict[str, Any]:
    """
    Placeholder for Azure AI Health Insights.

    For now:
    - Normalizes symptoms list.
    - Maps mood → mental_state.
    - Returns a dummy clinical_summary and confidence.

    Later:
    - Replace the internals with a call to Azure Health Insights,
      keeping the same output structure.
    """
    symptoms: List[str] = user_input.get("symptoms") or []
    if isinstance(symptoms, str):
        symptoms = [symptoms]

    mood = user_input.get("mood", "neutral")

    return {
        "normalized_symptoms": symptoms,
        "mental_state": mood,
        "clinical_summary": "Temporary clinical normalization (Azure Health Insights stub).",
        "confidence": 0.7,
    }
