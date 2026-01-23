from typing import Any, Dict
from openai import OpenAI, RateLimitError
from app.services.config import get_settings

settings = get_settings()


class GeminiProvider:
    """
    AI provider using Gemini via OpenAI-compatible client.
    Used by the central backend to answer general health questions.
    """

    def __init__(self) -> None:
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY missing from .env")
        self.client = OpenAI(
            api_key=settings.GEMINI_API_KEY,
            base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        )

    def analyze(self, clinical_signals: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze normalized clinical signals (user question + optional symptoms)
        and return an explanation + confidence.

        On rate limit, returns a conservative fallback instead of raising.
        """
        question = clinical_signals.get("question") or clinical_signals.get(
            "clinical_summary"
        ) or "The user asked a general health question."

        prompt = f"""
You are Viora's medical information assistant.
You are NOT a doctor and you do NOT diagnose or prescribe.

Your role:
- Answer general health questions such as treatments and typical healing times
- Explain options in simple, non-technical language
- Reassure the user and encourage them to seek in-person care when needed
- Never give specific medication doses or prescriptions
- Emphasize that this is general information, not personal medical advice

User question and context:
{question}

If symptoms are mentioned, list common causes and red-flag symptoms that
should make the user seek urgent medical care.
"""

        try:
            response = self.client.chat.completions.create(
                model=settings.GEMINI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You provide general, non-diagnostic health information only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                max_tokens=settings.MAX_TOKENS_NURSE_REPLY,
                temperature=settings.TEMPERATURE_NURSE_REPLY,
            )
            # content may be None; normalize to empty string
            content = response.choices[0].message.content or ""
            print(f"✅ Gemini response received: {len(content)} chars")
            return {
                "explanation": content,
                "confidence": 0.85,
            }

        except RateLimitError as e:
            # Quota exhausted / free tier = 0 → safe, non-blocking fallback
            print(f"⚠️ Gemini rate limit hit in central backend: {e}")
            return {
                "explanation": (
                    "Right now the AI service is temporarily unavailable because it "
                    "has reached its current usage limit. This is general information "
                    "only. Please monitor how you feel and contact a doctor or "
                    "emergency services if your symptoms are severe, worsening, or "
                    "worrying you."
                ),
                "confidence": 0.2,
            }

        except Exception as e:
            # Other errors can still be treated as failure (upstream will handle)
            print(f"❌ Gemini error: {type(e).__name__}: {e}")
            raise RuntimeError(f"Gemini failed: {e}")
