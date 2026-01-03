from flask import Blueprint, jsonify
from app.db.repository import get_all_patients, get_patient

doctor_bp = Blueprint("doctor", __name__, url_prefix="/doctor")


@doctor_bp.route("/patients", methods=["GET"])
def list_patients():
    return jsonify(get_all_patients()), 200


@doctor_bp.route("/patient/<patient_id>", methods=["GET"])
def patient_detail(patient_id):
    record = get_patient(patient_id)

    if not record:
        return jsonify({"error": "Patient not found"}), 404

    return jsonify(record), 200
