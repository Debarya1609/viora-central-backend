import os
from functools import lru_cache


class Settings:
    """
    Central config for AI services.

    Gemini (Google AI Studio) is the primary provider for the
    general health assistant (chatbot / nurse responses).
    Values come from environment variables.
    """

    # --- General ---
    ENV: str = os.getenv("ENV", "local")

    # --- Gemini (Primary) ---
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv(
        "GEMINI_MODEL",
        "gemini-flash-latest",  # Fast, cost-effective default
    )

    # --- Safety / limits ---
    MAX_TOKENS_NURSE_REPLY: int = int(os.getenv("MAX_TOKENS_NURSE_REPLY", "500"))
    TEMPERATURE_NURSE_REPLY: float = float(
        os.getenv("TEMPERATURE_NURSE_REPLY", "0.4")
    )

    # --- Database ---
    POSTGRES_URI: str = os.getenv("POSTGRES_URI", "")

    # --- Validation ---
    def validate(self) -> None:
        """Check that required settings are configured."""
        if not self.GEMINI_API_KEY:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. "
                "Create a key in Google AI Studio and add it to your environment."
            )
        if not self.POSTGRES_URI:
            raise RuntimeError(
                "POSTGRES_URI is not set. "
                "Set it in environment variables or your .env file."
            )


@lru_cache
def get_settings() -> Settings:
    """
    Singleton-style accessor.

    Usage:
        from app.services.config import get_settings
        settings = get_settings()
    """
    settings = Settings()
    settings.validate()
    return settings
