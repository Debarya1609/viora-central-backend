# app/db/models/interaction.py

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass
class Interaction:
    """
    Represents a single AI–patient interaction or analysis snapshot.
    This is a DB-facing model; repository.py will handle actual persistence.
    """

    id: Optional[int]          # DB primary key (can be None before insert)
    patient_id: str
    source: str                # e.g. "daily_intake", "nurse_chat", "analysis"
    message: Optional[str]     # raw user message, if applicable
    risk_level: str            # "LOW" | "MEDIUM" | "HIGH"
    clinical_signals: Dict[str, Any]
    ai_explanation: Optional[str]
    confidence: Optional[float]
    escalation: Dict[str, Any]
    safety_flags: Dict[str, Any]
    created_at: datetime

    def to_dict(self) -> Dict[str, Any]:
        """
        Serialize to a plain dict for DB/JSON usage.
        """
        data = asdict(self)
        # Ensure datetime is ISO string for JSON/SQL
        data["created_at"] = self.created_at.isoformat()
        return data

    @staticmethod
    def from_pipeline_output(
        patient_id: str,
        source: str,
        user_message: Optional[str],
        pipeline_output: Dict[str, Any],
    ) -> "Interaction":
        """
        Helper to build an Interaction from run_central_ai_pipeline output.
        """
        return Interaction(
            id=None,
            patient_id=patient_id,
            source=source,
            message=user_message,
            risk_level=pipeline_output.get("risk_level", "LOW"),
            clinical_signals=pipeline_output.get("clinical_signals") or {},
            ai_explanation=pipeline_output.get("ai_explanation"),
            confidence=pipeline_output.get("confidence"),
            escalation=pipeline_output.get("escalation") or {},
            safety_flags=pipeline_output.get("safety_flags") or {},
            created_at=datetime.utcnow(),
        )
