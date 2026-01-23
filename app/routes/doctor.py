from flask import Blueprint, jsonify, request
from app.db.repository import get_all_patients, get_patient
from app.services.ai_orchestrator import run_central_ai_pipeline
from app.services.counselling_engine import generate_response

doctor_bp = Blueprint("doctor", __name__, url_prefix="/doctor")


@doctor_bp.route("/patients", methods=["GET"])
def list_patients():
    patients = get_all_patients()
    return jsonify(patients), 200


@doctor_bp.route("/patient/<patient_id>", methods=["GET"])
def patient_detail(patient_id):
    record = get_patient(patient_id)

    if not record:
        return jsonify({"error": "Patient not found"}), 404

    return jsonify(record), 200


@doctor_bp.route("/ask-nurse", methods=["POST"])
def ask_nurse():
    """
    Main endpoint your Viora backend/app will call for the health assistant.

    Expected JSON (current version):
      {
        "message": "What are the treatments for fever?",
        "symptoms": [...],          # optional
        "mood": "anxious",          # optional
        "days_post_discharge": 3    # optional, not required
      }

    The assistant provides general health information only,
    not diagnosis or prescriptions.
    """
    data = request.get_json(silent=True) or {}

    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "message is required"}), 400

    try:
        # Run central AI pipeline (signals, risk, escalation, safety).
        # For this version it works on question + optional symptoms/mood only.
        ai_result = run_central_ai_pipeline(data)

        risk_level = ai_result.get("risk_level", "LOW")
        counselling = generate_response(risk_level, ai_result)

        response_payload = {
            # patient_id is optional / may be None in this generic mode
            "patient_id": data.get("patient_id"),
            "risk_level": risk_level,
            "clinical_signals": ai_result.get("clinical_signals"),
            "ai_explanation": ai_result.get("ai_explanation"),
            "confidence": ai_result.get("confidence"),
            "escalation": ai_result.get("escalation"),
            "safety_flags": ai_result.get("safety_flags"),
            "disclaimer": ai_result.get("disclaimer"),
            "counselling": counselling,  # { message, tone }
        }

        return jsonify(response_payload), 200

    except Exception as e:
        print("ask-nurse error:", e)
        return (
            jsonify(
                {
                    "error": "Failed to process health assistant request",
                    "details": "ask_nurse_pipeline_error",
                }
            ),
            500,
        )
