from typing import Any, Dict

def enforce_safety(response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Attach safety information and disclaimers to the AI output.
    Mutates and returns the same dict.
    """
    response["disclaimer"] = (
        "This guidance is informational and does not replace professional medical advice or an emergency visit."
    )
    return response
