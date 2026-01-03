def check_escalation(risk_level: str, clinical_signals: dict) -> dict:
    """
    Determines whether doctor intervention is required.
    Central escalation authority.
    """

    escalation_required = False
    reason = None

    if risk_level == "HIGH":
        escalation_required = True
        reason = "High risk detected"

    # Example signal-based escalation
    if clinical_signals.get("fever") is True:
        escalation_required = True
        reason = "Persistent fever"

    return {
        "requires_doctor": escalation_required,
        "reason": reason
    }
