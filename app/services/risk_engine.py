from typing import Any, Dict, List

def classify_risk(raw_input: Dict[str, Any]) -> str:
    """
    Classify risk based on clinical signals.

    Expected input:
      {
        "clinical_signals": {
          "normalized_symptoms": [...],
          "mental_state": "neutral" | "anxious" | "depressed" | ...
        },
        "days_post_discharge": int | None
      }
    """
    clinical_signals: Dict[str, Any] = raw_input.get("clinical_signals", {}) or {}

    symptoms: List[str] = clinical_signals.get("normalized_symptoms") or []
    if isinstance(symptoms, str):
        symptoms = [symptoms]

    mood: str = str(clinical_signals.get("mental_state", "")).lower()
    days_post_discharge = raw_input.get("days_post_discharge")

    # Red‑flag physical symptoms → HIGH risk
    if "chest pain" in symptoms or "shortness of breath" in symptoms:
        return "HIGH"

    # Very early post‑discharge + concerning mood → MEDIUM
    if mood in ["anxious", "depressed"]:
        return "MEDIUM"

    # Optional: if very early post‑discharge, bump LOW → MEDIUM
    if isinstance(days_post_discharge, (int, float)) and days_post_discharge <= 2:
        return "MEDIUM"

    return "LOW"
