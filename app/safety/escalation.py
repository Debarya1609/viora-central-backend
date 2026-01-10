from typing import Any, Dict

def check_escalation(risk_level: str, clinical_signals: Dict[str, Any]) -> Dict[str, Any]:
    """
    Decide if escalation to a human clinician is needed.
    Central escalation authority.
    """

    escalation_required = False
    reason: str | None = None

    risk = (risk_level or "").upper()

    # 1) High risk from risk engine → always escalate
    if risk == "HIGH":
        escalation_required = True
        reason = "High risk detected by central AI pipeline."

    # 2) Example signal-based escalation
    # If you later add structured flags into clinical_signals
    # like {"fever": True, "temperature_c": 38.5}, this stays valid.
    if clinical_signals.get("fever") is True:
        escalation_required = True
        reason = "Persistent fever reported."

    return {
        "requires_doctor": escalation_required,
        "reason": reason,
    }
