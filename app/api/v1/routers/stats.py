from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.session import get_session
from app.models.models import CRMEntry, Chat, Message

router = APIRouter(tags=["Stats"])

@router.get("/stats/summary", response_model=dict)
async def stats_summary(session: AsyncSession = Depends(get_session)):
    total_entries = (await session.execute(select(func.count()).select_from(CRMEntry))).scalar_one()
    total_chats = (await session.execute(select(func.count()).select_from(Chat))).scalar_one()
    total_messages = (await session.execute(select(func.count()).select_from(Message))).scalar_one()
    return {"total_entries": total_entries, "total_chats": total_chats, "total_messages": total_messages}
