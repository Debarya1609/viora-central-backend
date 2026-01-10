from flask import Blueprint, request, jsonify

intake_bp = Blueprint("intake", __name__, url_prefix="/intake")


@intake_bp.route("/daily", methods=["POST"])
def daily_intake():
    """
    Basic daily check-in intake.

    Expected JSON:
      {
        "patient_id": "123",        # recommended
        "symptoms": [...],
        "mood": "okay",
        "medications": [...]
      }
    """
    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Invalid payload"}), 400

    required = ["symptoms", "mood", "medications"]
    missing = [field for field in required if field not in data]

    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    # Later we will add:
    # - persist this intake
    # - optionally call /analysis/analyze in the background

    return jsonify(
        {
            "status": "received",
            "next": "central_analysis",
        }
    ), 200
