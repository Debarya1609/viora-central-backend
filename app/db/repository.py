from psycopg2.extras import Json
from app.db.postgres import conn


def upsert_patient_intelligence(data: dict):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO patient_intelligence (
                patient_id, risk_level, clinical_signals,
                ai_explanation, confidence, escalation,
                safety_flags, last_updated
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,NOW())
            ON CONFLICT (patient_id) DO UPDATE SET
                risk_level = EXCLUDED.risk_level,
                clinical_signals = EXCLUDED.clinical_signals,
                ai_explanation = EXCLUDED.ai_explanation,
                confidence = EXCLUDED.confidence,
                escalation = EXCLUDED.escalation,
                safety_flags = EXCLUDED.safety_flags,
                last_updated = NOW();
        """, (
            data["patient_id"],
            data["risk_level"],
            Json(data["clinical_signals"]),      # ✅ FIX
            data.get("ai_explanation"),
            data.get("confidence"),
            Json(data.get("escalation")),         # ✅ FIX
            Json(data.get("safety_flags"))        # ✅ FIX
        ))


def get_all_patients():
    with conn.cursor() as cur:
        cur.execute("""
            SELECT patient_id, risk_level, last_updated
            FROM patient_intelligence
            ORDER BY last_updated DESC
        """)
        return cur.fetchall()


def get_patient(patient_id: str):
    with conn.cursor() as cur:
        cur.execute("""
            SELECT *
            FROM patient_intelligence
            WHERE patient_id = %s
        """, (patient_id,))
        return cur.fetchone()


def record_doctor_action(patient_id: str, action: str):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO doctor_actions (patient_id, action)
            VALUES (%s, %s)
        """, (patient_id, action))

        cur.execute("""
            UPDATE patient_intelligence
            SET doctor_action = %s
            WHERE patient_id = %s
        """, (action, patient_id))
