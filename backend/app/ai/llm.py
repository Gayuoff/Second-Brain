"""A small interface to the language model, so the Architect never depends on a vendor SDK directly
and tests can swap in a fake that costs nothing.
"""

from typing import Protocol

from app.core.config import Settings


class LLMError(Exception):
    """The model could not answer. `message` is safe to show to people."""


class LLM(Protocol):
    name: str

    def generate_json(self, system: str, prompt: str) -> str:
        """The model's reply to `prompt`, as a JSON document (unparsed)."""
        ...


class GeminiLLM:
    """Gemini through an AI Studio key, or through Vertex AI on a Google Cloud project."""

    def __init__(self, settings: Settings, model: str | None = None) -> None:
        from google import genai
        from google.genai import types

        self._types = types
        self.name = model or settings.gemini_model
        http = types.HttpOptions(timeout=90_000)
        if settings.google_genai_use_vertexai:
            self._client = genai.Client(
                vertexai=True,
                project=settings.google_cloud_project,
                location=settings.google_cloud_location,
                http_options=http,
            )
        else:
            self._client = genai.Client(api_key=settings.gemini_api_key, http_options=http)

    def generate_json(self, system: str, prompt: str) -> str:
        config = self._types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",
            temperature=0.5,
        )
        try:
            response = self._client.models.generate_content(
                model=self.name, contents=prompt, config=config
            )
        except Exception as error:
            raise LLMError(_explain(error)) from error
        if not response.text:
            raise LLMError("The AI returned an empty answer.")
        return response.text


def configured_llm(settings: Settings) -> LLM | None:
    """The model to use, or None when no AI is configured (the app then uses templates)."""
    if settings.google_genai_use_vertexai:
        return GeminiLLM(settings) if settings.google_cloud_project else None
    return GeminiLLM(settings) if settings.gemini_api_key else None


def _explain(error: Exception) -> str:
    text = str(error)
    if "402" in text or "credits are depleted" in text:
        return "The AI's credit is used up. Add credit or switch to Vertex AI."
    if "429" in text or "RESOURCE_EXHAUSTED" in text:
        return "The AI is busy right now. Try again in a moment."
    if "404" in text:
        return "The configured AI model isn't available to this account."
    if "401" in text or "403" in text or "PERMISSION_DENIED" in text:
        return "The AI rejected our credentials. Check the API key or Google Cloud login."
    return "The AI couldn't be reached."
