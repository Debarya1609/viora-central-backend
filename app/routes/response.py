# app/routes/response.py

from typing import Any, Dict, Tuple
from flask import jsonify


def success(data: Dict[str, Any] | list[Any], status_code: int = 200) -> Tuple[Any, int]:
    """
    Standard success wrapper.

    Example:
        return success({"foo": "bar"}, 201)
    """
    return jsonify(data), status_code


def error(message: str, status_code: int = 400, details: Dict[str, Any] | None = None) -> Tuple[Any, int]:
    """
    Standard error wrapper.

    Example:
        return error("Missing patient_id", 400)
    """
    payload: Dict[str, Any] = {"error": message}
    if details:
        payload["details"] = details
    return jsonify(payload), status_code


def validation_error(missing_fields: list[str]) -> Tuple[Any, int]:
    """
    Helper specifically for validation errors with missing fields.
    """
    return error(
        "Missing required fields",
        status_code=400,
        details={"missing": missing_fields},
    )


def ai_unavailable_error() -> Tuple[Any, int]:
    """
    Optional helper for when the central AI (Gemini) is down or rate-limited.
    """
    return error(
        "AI service temporarily unavailable",
        status_code=503,
        details={
            "reason": "ai_unavailable",
            "message": (
                "The health assistant is temporarily unavailable or has reached its "
                "usage limit. Please try again later or contact a healthcare professional "
                "directly if you have urgent concerns."
            ),
        },
    )
