"""Gemini API client with graceful fallback to mock responses."""

import json
import logging

from app.config import get_settings

logger = logging.getLogger(__name__)

# Late import to avoid hard dependency if key is missing
_model = None


def _get_model():
    global _model
    if _model is not None:
        return _model

    settings = get_settings()
    if not settings.gemini_api_key:
        logger.warning("GEMINI_API_KEY not set — AI will use fallback recommendations")
        return None

    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.gemini_api_key)
        _model = genai.GenerativeModel("gemini-2.0-flash")
        return _model
    except Exception as e:
        logger.error(f"Failed to initialize Gemini: {e}")
        return None


async def generate_recommendation(prompt: str) -> dict | None:
    """
    Send prompt to Gemini and parse JSON response.
    Returns parsed dict or None if unavailable/failed.
    """
    model = _get_model()
    if model is None:
        return None

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Strip markdown code fences if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
        if text.startswith("json"):
            text = text[4:]

        return json.loads(text.strip())
    except Exception as e:
        logger.error(f"Gemini generation failed: {e}")
        return None
