from flask import Blueprint, request, jsonify

intake_bp = Blueprint("intake", __name__, url_prefix="/intake")

@intake_bp.route("/daily", methods=["POST"])
def daily_intake():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid payload"}), 400

    required = ["symptoms", "mood", "medications"]

    missing = [r for r in required if r not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    return jsonify({
        "status": "received",
        "next": "central_analysis"
    }), 200
