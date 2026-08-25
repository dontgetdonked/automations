import json
import logging

import httpx

from app.ai.prompts import build_extraction_messages
from app.config import settings

logger = logging.getLogger(__name__)

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

EXTRACTION_FIELDS = (
    "intent",
    "name",
    "phone",
    "location",
    "property_type",
    "area_m2",
    "service",
    "budget",
    "timeline",
)


async def extract_lead_info(message: str, history: list[dict]) -> dict:
    """AI only understands language and returns structured data. It never decides
    what happens next in the conversation -- that logic lives in services/leads.py."""
    payload = {
        "model": settings.groq_model,
        "messages": build_extraction_messages(message, history),
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }
    headers = {"Authorization": f"Bearer {settings.groq_api_key}"}

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(GROQ_URL, json=payload, headers=headers)
            response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("AI extraction request failed")
        return {}

    content = response.json()["choices"][0]["message"]["content"]
    try:
        data = json.loads(content)
    except (json.JSONDecodeError, TypeError):
        logger.warning("AI returned non-JSON content: %r", content)
        return {}

    return {field: data.get(field) for field in EXTRACTION_FIELDS if data.get(field) is not None}
