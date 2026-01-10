# app/db/repository.py

from typing import Any, Dict, List, Optional

from psycopg2.extras import RealDictCursor
from app.db.postgres import conn  # uses POSTGRES_URI


# --- helpers ---------------------------------------------------------------


def _get_cursor():
    """
    Return a RealDictCursor for the shared connection.
    Caller is responsible for commit on write operations.
    """
    return conn.cursor(cursor_factory=RealDictCursor)


# --- patients --------------------------------------------------------------


def get_all_patients() -> List[Dict[str, Any]]:
    """
    Return a list of patients from the existing `patients` table.

    Current columns:
      - id
      - date_of_birth
      - gender
      - emergency_contact_name
      - emergency_contact_phone
      - medical_summary
    """
    with _get_cursor() as cur:
        cur.execute(
            """
            SELECT
                id,
                date_of_birth,
                gender,
                emergency_contact_name,
                emergency_contact_phone,
                medical_summary
            FROM patients
            ORDER BY id
            """
        )
        rows = cur.fetchall()
    return [dict(row) for row in rows]


def get_patient(patient_id: str) -> Optional[Dict[str, Any]]:
    """
    Return a single patient by id, or None if not found.
    """
    with _get_cursor() as cur:
        cur.execute(
            """
            SELECT
                id,
                date_of_birth,
                gender,
                emergency_contact_name,
                emergency_contact_phone,
                medical_summary
            FROM patients
            WHERE id = %s
            """,
            (patient_id,),
        )
        row = cur.fetchone()
    return dict(row) if row else None


# --- AI intelligence snapshots ---------------------------------------------


def upsert_patient_intelligence(result: Dict[str, Any]) -> None:
    """
    Persist the output from run_central_ai_pipeline into patient_ai_intelligence.

    Expected `result` keys:
      - patient_id
      - risk_level
      - clinical_signals (dict)
      - ai_explanation (str | None)
      - confidence (float | None)
      - escalation (dict)
      - safety_flags (dict)
    """
    patient_id = result.get("patient_id")
    if not patient_id:
        # nothing to store
        return

    with _get_cursor() as cur:
        cur.execute(
            """
            INSERT INTO patient_ai_intelligence (
                patient_id,
                risk_level,
                clinical_signals,
                ai_explanation,
                confidence,
                escalation,
                safety_flags
            )
            VALUES (%s, %s, %s::jsonb, %s, %s, %s::jsonb, %s::jsonb)
            """,
            (
                patient_id,
                result.get("risk_level", "LOW"),
                result.get("clinical_signals") or {},
                result.get("ai_explanation"),
                result.get("confidence"),
                result.get("escalation") or {},
                result.get("safety_flags") or {},
            ),
        )
    # Commit after write
    conn.commit()


def get_latest_intelligence(patient_id: str) -> Optional[Dict[str, Any]]:
    """
    Optional helper: get the latest AI snapshot for a patient.
    Useful if you want to show last risk assessment in the app.
    """
    with _get_cursor() as cur:
        cur.execute(
            """
            SELECT
                id,
                patient_id,
                risk_level,
                clinical_signals,
                ai_explanation,
                confidence,
                escalation,
                safety_flags,
                created_at
            FROM patient_ai_intelligence
            WHERE patient_id = %s
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (patient_id,),
        )
        row = cur.fetchone()
    return dict(row) if row else None
