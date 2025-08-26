from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import settings
from app.models.models import User, CRMEntry
from sqlalchemy import select

engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def sync_crm_from_users():
    async with SessionLocal() as session:
        res = await session.execute(select(User))
        users = res.scalars().all()
        new_count = 0
        for u in users:
            exists = (await session.execute(select(CRMEntry).where(CRMEntry.user_id == u.id))).scalar_one_or_none()
            if not exists:
                entry = CRMEntry(user_id=u.id, email=u.email, display_name=u.display_name, member_type=u.member_type)
                session.add(entry)
                new_count += 1
        await session.commit()
        return {"created": new_count}
