import logging

import httpx
from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.database import get_session
from app.services.conversations import handle_incoming_message

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhooks/instagram", tags=["instagram"])

GRAPH_MESSAGES_URL = (
    f"https://graph.facebook.com/{settings.instagram_graph_api_version}/me/messages"
)


@router.get("")
async def verify_webhook(request: Request) -> Response:
    params = request.query_params
    if (
        params.get("hub.mode") == "subscribe"
        and params.get("hub.verify_token") == settings.instagram_verify_token
    ):
        return Response(content=params.get("hub.challenge", ""), media_type="text/plain")
    return Response(status_code=403)


@router.post("")
async def receive_webhook(request: Request, session: AsyncSession = Depends(get_session)) -> dict:
    payload = await request.json()

    for entry in payload.get("entry", []):
        for event in entry.get("messaging", []):
            message = event.get("message", {})
            if message.get("is_echo"):
                continue  # skip messages sent by our own page

            sender_id = event.get("sender", {}).get("id")
            text = message.get("text")
            if not sender_id or not text:
                continue

            reply = await handle_incoming_message(session, sender_id, text)
            await send_instagram_message(sender_id, reply)

    return {"status": "ok"}


async def send_instagram_message(recipient_id: str, text: str) -> None:
    payload = {"recipient": {"id": recipient_id}, "message": {"text": text}}
    params = {"access_token": settings.instagram_page_access_token}

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(GRAPH_MESSAGES_URL, params=params, json=payload)
            response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Failed to send Instagram message to %s", recipient_id)
