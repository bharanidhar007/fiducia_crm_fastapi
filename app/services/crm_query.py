from typing import Sequence, Optional, Literal
from sqlalchemy import select, func, desc, asc, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.models import CRMEntry, CRMEntryTag, Tag

SortField = Literal["created_at", "updated_at", "display_name", "email", "member_type"]

async def list_crm_entries(
    session: AsyncSession,
    tags: list[str] | None = None,
    tag_match: Literal["any", "all"] = "any",
    member_type: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: SortField = "updated_at",
    order: Literal["asc", "desc"] = "desc",
    limit: int = 50,
    offset: int = 0,
) -> tuple[Sequence[CRMEntry], int]:
    q = select(CRMEntry)
    if search:
        s = f"%{search.lower()}%"
        q = q.where(
            or_(
                func.lower(CRMEntry.display_name).like(s),
                func.lower(CRMEntry.email).like(s),
                func.lower(CRMEntry.notes).like(s),
            )
        )
    if member_type:
        q = q.where(CRMEntry.member_type == member_type)
    if tags:
        q = q.join(CRMEntry.tags).join(CRMEntryTag.tag)
        if tag_match == "all":
            for t in tags:
                alias_q = select(CRMEntryTag.crm_entry_id).join(Tag).where(Tag.name == t)
                q = q.where(CRMEntry.id.in_(alias_q))
        else:
            q = q.where(Tag.name.in_(tags))
    total = (await session.execute(q.with_only_columns(func.count()).order_by(None))).scalar_one()
    sort_col = {
        "created_at": CRMEntry.created_at,
        "updated_at": CRMEntry.updated_at,
        "display_name": CRMEntry.display_name,
        "email": CRMEntry.email,
        "member_type": CRMEntry.member_type,
    }[sort_by]
    q = q.order_by(asc(sort_col) if order == "asc" else desc(sort_col)).limit(limit).offset(offset)
    res = (await session.execute(q)).scalars().all()
    return res, total
