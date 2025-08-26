from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_session
from app.models.models import Chat, Message
from app.schemas.schemas import ChatOut, MessageOut

router = APIRouter(tags=["Chats"])

@router.get("/chats/{chat_id}", response_model=ChatOut)
async def get_chat(chat_id: int, session: AsyncSession = Depends(get_session)):
    chat = await session.get(Chat, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return ChatOut.model_validate(chat)

@router.get("/chats/{chat_id}/messages", response_model=list[MessageOut])
async def list_messages(chat_id: int, session: AsyncSession = Depends(get_session)):
    chat = await session.get(Chat, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    res = await session.execute(select(Message).where(Message.chat_id == chat_id).order_by(Message.created_at.asc()))
    return [MessageOut.model_validate(m) for m in res.scalars().all()]
