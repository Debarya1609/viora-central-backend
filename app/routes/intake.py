from flask import Blueprint, request, jsonify

intake_bp = Blueprint("intake", __name__, url_prefix="/intake")


@intake_bp.route("/daily", methods=["POST"])
def daily_intake():
    """
    Basic daily check-in intake.

    For now this endpoint simply acknowledges a generic check-in.
    It does NOT feed into the Gemini health assistant yet.

    Expected JSON (all fields optional for now):
      {
        "patient_id": "123",         # optional
        "symptoms": [...],           # optional
        "mood": "okay",              # optional
        "medications": [...]         # optional
      }
    """
    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid payload"}), 400

    # Make everything optional for this version
    symptoms = data.get("symptoms") or []
    mood = data.get("mood") or "unknown"
    medications = data.get("medications") or []

    # Later:
    # - persist this intake
    # - optionally call /analysis/analyze or /doctor/ask-nurse in the background

    return jsonify(
        {
            "status": "received",
            "summary": {
                "symptoms_count": len(symptoms),
                "mood": mood,
                "medications_count": len(medications),
            },
            "next": "central_analysis_planned",
        }
    ), 200
