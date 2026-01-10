from flask import Blueprint, request, jsonify
from app.services.ai_orchestrator import run_central_ai_pipeline
from app.db.repository import upsert_patient_intelligence

analysis_bp = Blueprint("analysis", __name__)


@analysis_bp.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}

    patient_id = data.get("patient_id")
    if not patient_id:
        return jsonify({"error": "patient_id required"}), 400

    try:
        # Central pipeline: signals → risk → escalation → safety
        result = run_central_ai_pipeline(data)
    except Exception as e:
        print("central AI pipeline error:", e)
        return (
            jsonify(
                {
                    "error": "Failed to analyze patient context",
                    "details": "central_pipeline_error",
                }
            ),
            500,
        )

    # Persist intelligence snapshot for this patient (optional analytics)
    try:
        upsert_patient_intelligence(result)
    except Exception as e:
        # Do not fail the request if persistence fails
        print("upsert_patient_intelligence error:", e)

    return jsonify(result), 200
