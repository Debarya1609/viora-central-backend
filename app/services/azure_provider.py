# app/services/azure_provider.py

from typing import Any, Dict, List
import httpx
from app.services.config import get_settings

settings = get_settings()


class AzureProvider:
    """
    Primary AI provider: Azure OpenAI chat using normalized clinical signals.
    """

    def analyze(self, clinical_signals: Dict[str, Any]) -> Dict[str, Any]:
        if not (settings.AZURE_OPENAI_ENDPOINT and settings.AZURE_OPENAI_API_KEY):
            raise RuntimeError("Azure OpenAI not configured")

        system_prompt = (
            "You are VIORA, an AI nurse helping post-operative patients. "
            "You receive normalized clinical signals and must:\n"
            "- Explain the situation in simple language.\n"
            "- Be cautious and avoid firm medical diagnoses.\n"
            "- Encourage contacting a doctor or emergency services for red flags.\n"
        )

        user_context_lines: List[str] = []
        symptoms = clinical_signals.get("normalized_symptoms") or []
        if isinstance(symptoms, str):
            symptoms = [symptoms]
        if symptoms:
            user_context_lines.append(f"Symptoms: {', '.join(symptoms)}")

        mood = clinical_signals.get("mental_state")
        if mood:
            user_context_lines.append(f"Mood: {mood}")

        summary = clinical_signals.get("clinical_summary")
        if summary:
            user_context_lines.append(f"Clinical summary: {summary}")

        user_message = "\n".join(user_context_lines) or "No clinical signals provided."

        url = (
            f"{settings.AZURE_OPENAI_ENDPOINT}/openai/deployments/"
            f"{settings.AZURE_OPENAI_DEPLOYMENT}/chat/completions"
            f"?api-version={settings.AZURE_OPENAI_API_VERSION}"
        )

        payload = {
            "model": settings.AZURE_OPENAI_DEPLOYMENT,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": settings.TEMPERATURE_NURSE_REPLY,
            "max_tokens": settings.MAX_TOKENS_NURSE_REPLY,
        }

        headers = {
            "Content-Type": "application/json",
            "api-key": settings.AZURE_OPENAI_API_KEY,
        }

        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        content = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        )

        return {
            "explanation": content,
            "confidence": 0.8,
        }
