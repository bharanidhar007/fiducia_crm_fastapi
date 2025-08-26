from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, Literal
from app.db.session import get_session
from app.models.models import CRMEntry, CRMEntryTag, Tag, Chat, Message
from app.schemas.schemas import CRMEntryCreate, CRMEntryOut, CRMEntryUpdate, TagOut, ChatOut, MessageCreate, MessageOut
from app.services.crm_query import list_crm_entries

router = APIRouter(tags=["CRM"])

@router.get("/crm/entries", response_model=dict)
async def get_crm_entries(
    session: AsyncSession = Depends(get_session),
    tags: Optional[list[str]] = Query(default=None),
    tag_match: Literal["any", "all"] = "any",
    member_type: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: Literal["created_at", "updated_at", "display_name", "email", "member_type"] = "updated_at",
    order: Literal["asc", "desc"] = "desc",
    limit: int = 50,
    offset: int = 0,
):
    entries, total = await list_crm_entries(session, tags, tag_match, member_type, search, sort_by, order, limit, offset)
    out = []
    for e in entries:
        tag_objs = [TagOut.model_validate(t.tag) for t in e.tags]
        out.append(CRMEntryOut.model_validate({**e.__dict__, "tags": tag_objs}))
    return {"items": out, "total": total, "limit": limit, "offset": offset}

@router.post("/crm/entries", response_model=CRMEntryOut, status_code=201)
async def create_crm_entry(payload: CRMEntryCreate, session: AsyncSession = Depends(get_session)):
    entry = CRMEntry(**payload.model_dump())
    session.add(entry)
    await session.commit()
    await session.refresh(entry)
    return CRMEntryOut.model_validate(entry)

@router.patch("/crm/entries/{entry_id}", response_model=CRMEntryOut)
async def update_crm_entry(entry_id: int, payload: CRMEntryUpdate, session: AsyncSession = Depends(get_session)):
    entry = await session.get(CRMEntry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(entry, k, v)
    await session.commit()
    await session.refresh(entry)
    return CRMEntryOut.model_validate(entry)

@router.post("/crm/entries/{entry_id}/tags/{tag_name}", response_model=CRMEntryOut)
async def add_tag(entry_id: int, tag_name: str, session: AsyncSession = Depends(get_session)):
    entry = await session.get(CRMEntry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    tag = (await session.execute(select(Tag).where(Tag.name == tag_name))).scalar_one_or_none()
    if not tag:
        tag = Tag(name=tag_name)
        session.add(tag)
        await session.flush()
    existing = (await session.execute(select(CRMEntryTag).where(CRMEntryTag.crm_entry_id == entry.id, CRMEntryTag.tag_id == tag.id))).scalar_one_or_none()
    if not existing:
        session.add(CRMEntryTag(crm_entry_id=entry.id, tag_id=tag.id))
    await session.commit()
    await session.refresh(entry)
    return CRMEntryOut.model_validate(entry)

@router.delete("/crm/entries/{entry_id}/tags/{tag_name}", response_model=CRMEntryOut)
async def remove_tag(entry_id: int, tag_name: str, session: AsyncSession = Depends(get_session)):
    entry = await session.get(CRMEntry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    tag = (await session.execute(select(Tag).where(Tag.name == tag_name))).scalar_one_or_none()
    if tag:
        link = (await session.execute(select(CRMEntryTag).where(CRMEntryTag.crm_entry_id == entry.id, CRMEntryTag.tag_id == tag.id))).scalar_one_or_none()
        if link:
            await session.delete(link)
            await session.commit()
    await session.refresh(entry)
    return CRMEntryOut.model_validate(entry)

@router.post("/crm/entries/{entry_id}/start_chat", response_model=ChatOut, status_code=201)
async def start_chat_from_entry(entry_id: int, session: AsyncSession = Depends(get_session)):
    entry = await session.get(CRMEntry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    chat = Chat(crm_entry_id=entry.id, user_id=entry.user_id)
    session.add(chat)
    await session.commit()
    await session.refresh(chat)
    return ChatOut.model_validate(chat)

@router.post("/chats/{chat_id}/messages", response_model=MessageOut, status_code=201)
async def add_message(chat_id: int, payload: MessageCreate, session: AsyncSession = Depends(get_session)):
    chat = await session.get(Chat, chat_id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    msg = Message(chat_id=chat.id, sender=payload.sender, content=payload.content)
    session.add(msg)
    await session.commit()
    await session.refresh(msg)
    return MessageOut.model_validate(msg)
