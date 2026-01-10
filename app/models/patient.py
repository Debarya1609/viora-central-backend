# app/db/models/patient.py

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, Optional, List


@dataclass
class Patient:
    """
    Basic patient record used by the central AI backend.
    Your primary clinical backend can own the full EMR;
    this model stores only what the AI service needs.
    """

    id: str                           
    full_name: Optional[str]
    date_of_birth: Optional[str]     
    gender: Optional[str]

    # Clinical context used by AI
    primary_condition: Optional[str]  # e.g. "post-op knee surgery"
    medications: List[str]
    allergies: List[str]
    risk_factors: List[str]           # e.g. ["hypertension", "diabetes"]

    # Meta
    created_at: datetime
    updated_at: datetime

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["created_at"] = self.created_at.isoformat()
        data["updated_at"] = self.updated_at.isoformat()
        return data

    @staticmethod
    def from_dict(row: Dict[str, Any]) -> "Patient":
        """
        Hydrate from a DB row (e.g. from psycopg cursor).
        """
        return Patient(
            id=str(row["id"]),
            full_name=row.get("full_name"),
            date_of_birth=row.get("date_of_birth"),
            gender=row.get("gender"),
            primary_condition=row.get("primary_condition"),
            medications=row.get("medications") or [],
            allergies=row.get("allergies") or [],
            risk_factors=row.get("risk_factors") or [],
            created_at=row.get("created_at", datetime.utcnow()),
            updated_at=row.get("updated_at", datetime.utcnow()),
        )
