from flask import Blueprint, request, jsonify
from app.db.repository import record_doctor_action

actions_bp = Blueprint("actions", __name__, url_prefix="/doctor/action")

@actions_bp.route("", methods=["POST"])
def doctor_action():
    data = request.get_json()

    if not data or "patient_id" not in data or "action" not in data:
        return jsonify({"error": "patient_id and action required"}), 400

    record_doctor_action(data["patient_id"], data["action"])

    return jsonify({"status": "action recorded"}), 200
