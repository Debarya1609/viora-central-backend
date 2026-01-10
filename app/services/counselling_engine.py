from typing import Any, Dict

def generate_response(risk_level: str, ai_output: Dict[str, Any]) -> Dict[str, str]:
    """
    Turn AI explanation + risk level into a patient-facing response
    with an appropriate counselling tone.
    """
    explanation: str = ai_output.get("ai_explanation") or ai_output.get("explanation") or ""

    risk = (risk_level or "").upper()

    if risk == "LOW":
        return {
            "message": explanation,
            "tone": "reassuring",   
        }

    if risk == "MEDIUM":
        return {
            "message": explanation,
            "tone": "supportive",  
        }

    # HIGH or anything unknown → treat as urgent
    return {
        "message": explanation,
        "tone": "urgent",          
    }
