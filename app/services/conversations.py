from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agent import extract_lead_info
from app.db.models import Conversation, Lead
from app.services.leads import LeadData, COMPLETION_MESSAGE, decide_next_action, next_question
from app.services.notifications import notify_manager


async def get_or_create_conversation(session: AsyncSession, sender_id: str) -> Conversation:
    result = await session.execute(select(Conversation).where(Conversation.sender_id == sender_id))
    conversation = result.scalar_one_or_none()
    if conversation is None:
        conversation = Conversation(sender_id=sender_id, history=[], extracted_data={})
        session.add(conversation)
        await session.flush()
    return conversation


def _append_message(conversation: Conversation, role: str, content: str) -> None:
    conversation.history = [
        *conversation.history,
        {"role": role, "content": content, "timestamp": datetime.now(timezone.utc).isoformat()},
    ]


async def handle_incoming_message(session: AsyncSession, sender_id: str, message: str) -> str:
    conversation = await get_or_create_conversation(session, sender_id)

    if conversation.status == "lead_created":
        # Lead already handed off to a human manager; stop automating this thread.
        return COMPLETION_MESSAGE

    _append_message(conversation, "user", message)

    extracted = await extract_lead_info(message, conversation.history)
    lead = LeadData.from_dict(conversation.extracted_data).merge(extracted)
    conversation.extracted_data = lead.__dict__

    action, field = decide_next_action(lead)

    if action == "ask":
        reply = next_question(field)
    else:
        await _create_lead(session, sender_id, lead)
        conversation.status = "lead_created"
        reply = COMPLETION_MESSAGE

    _append_message(conversation, "bot", reply)
    await session.commit()
    return reply


async def _create_lead(session: AsyncSession, sender_id: str, lead: LeadData) -> None:
    lead_row = Lead(sender_id=sender_id, **lead.__dict__)
    session.add(lead_row)
    await session.flush()
    await notify_manager(lead_row)
