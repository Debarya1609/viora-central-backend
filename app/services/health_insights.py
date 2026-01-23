from typing import Any, Dict, List


def extract_clinical_signals(user_input: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract structured clinical signals from user input for the health assistant.

    Normalizes:
    - message → question
    - symptoms → normalized_symptoms list
    - mood → mood
    - Generates a generic clinical summary (no detailed history/meds).
    """
    symptoms: List[str] = user_input.get("symptoms") or []
    if isinstance(symptoms, str):
        symptoms = [symptoms]

    question = (user_input.get("message") or "").strip()
    mood = (user_input.get("mood") or "neutral").lower()

    clinical_summary = (
        f"User question: {question or 'no explicit question provided'}. "
        f"Mood: {mood}. "
        f"Symptoms: {', '.join(symptoms) if symptoms else 'none reported'}."
    )

    return {
        "question": question,
        "normalized_symptoms": symptoms,
        "mood": mood,
        "clinical_summary": clinical_summary,
        "confidence": 0.85,
    }
