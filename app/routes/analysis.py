from flask import Blueprint, request, jsonify
from app.services.ai_orchestrator import run_central_ai_pipeline
from app.db.repository import upsert_patient_intelligence

analysis_bp = Blueprint("analysis", __name__)

@analysis_bp.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()

    if not data or "patient_id" not in data:
        return jsonify({"error": "patient_id required"}), 400

    result = run_central_ai_pipeline(data)

    upsert_patient_intelligence(result)

    return jsonify(result), 200
