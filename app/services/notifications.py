import logging

from aiogram import Bot

from app.config import settings
from app.db.models import Lead

logger = logging.getLogger(__name__)

_bot = Bot(token=settings.telegram_bot_token)

_LABELS = {
    "service": "Serviciu",
    "location": "Locație",
    "property_type": "Tip proprietate",
    "area_m2": "Suprafață",
    "name": "Nume",
    "phone": "Telefon",
    "budget": "Buget",
    "timeline": "Termen",
}


def _format_lead(lead: Lead) -> str:
    lines = ["🏗 <b>Lead nou — Renova Modern</b>"]
    for field, label in _LABELS.items():
        value = getattr(lead, field, None)
        if value is not None:
            lines.append(f"<b>{label}:</b> {value}")
    lines.append(f"<b>Instagram ID:</b> {lead.sender_id}")
    return "\n".join(lines)


async def notify_manager(lead: Lead) -> None:
    try:
        await _bot.send_message(
            chat_id=settings.telegram_manager_chat_id,
            text=_format_lead(lead),
            parse_mode="HTML",
        )
    except Exception:
        logger.exception("Failed to notify manager on Telegram for lead sender_id=%s", lead.sender_id)
