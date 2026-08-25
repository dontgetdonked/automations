from fastapi import APIRouter

from app.services.notifications import _bot

router = APIRouter(prefix="/webhooks/telegram", tags=["telegram"])


@router.post("/set")
async def set_webhook(url: str) -> dict:
    await _bot.set_webhook(url=url)
    return {"status": "ok"}


@router.delete("/set")
async def delete_webhook() -> dict:
    await _bot.delete_webhook()
    return {"status": "ok"}
