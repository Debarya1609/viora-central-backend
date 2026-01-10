# app/services/config.py

import os
from functools import lru_cache


class Settings:
    """
    Central config for AI services.
    Azure is primary; OpenRouter is optional fallback.
    Values come from environment variables so you can swap
    keys between local / cloud without code changes.
    """

    # --- General ---
    ENV: str = os.getenv("ENV", "local")

    # --- Azure OpenAI ---
    AZURE_OPENAI_ENDPOINT: str = os.getenv("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
    AZURE_OPENAI_API_KEY: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    AZURE_OPENAI_DEPLOYMENT: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "")
    AZURE_OPENAI_API_VERSION: str = os.getenv(
        "AZURE_OPENAI_API_VERSION",
        "2024-05-01-preview",  # default matches your deployment URL
    )

    # --- Azure Health Insights (stub for now) ---
    AZURE_HEALTH_INSIGHTS_ENDPOINT: str = os.getenv(
        "AZURE_HEALTH_INSIGHTS_ENDPOINT", ""
    ).rstrip("/")
    AZURE_HEALTH_INSIGHTS_API_KEY: str = os.getenv(
        "AZURE_HEALTH_INSIGHTS_API_KEY", ""
    )

    # --- Provider toggles ---
    USE_AZURE: bool = os.getenv("USE_AZURE", "true").lower() == "true"

    # OpenRouter is fallback only.
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL: str = os.getenv(
        "OPENROUTER_MODEL",
        "openrouter/auto",
    )
    USE_OPENROUTER_FALLBACK: bool = (
        os.getenv("USE_OPENROUTER_FALLBACK", "false").lower() == "true"
    )

    # --- Safety / limits ---
    MAX_TOKENS_NURSE_REPLY: int = int(os.getenv("MAX_TOKENS_NURSE_REPLY", "350"))
    TEMPERATURE_NURSE_REPLY: float = float(
        os.getenv("TEMPERATURE_NURSE_REPLY", "0.4")
    )

    # --- Database ---
    POSTGRES_URI: str = os.getenv("POSTGRES_URI", "")


@lru_cache
def get_settings() -> Settings:
    """
    Singleton-style accessor so you can:
        from app.services.config import get_settings
        settings = get_settings()
    """
    return Settings()
