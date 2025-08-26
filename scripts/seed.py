import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import settings
from app.models.models import User, CRMEntry, Tag, CRMEntryTag

engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def main():
    async with SessionLocal() as session:
        users = [
            User(external_id="ext_1", email="alice@example.com", display_name="Alice", member_type="member"),
            User(external_id="ext_2", email="bob@example.com", display_name="Bob", member_type="guest"),
        ]
        session.add_all(users)
        await session.flush()
        entries = [
            CRMEntry(user_id=users[0].id, email=users[0].email, display_name=users[0].display_name, member_type=users[0].member_type),
        ]
        session.add_all(entries)
        await session.flush()
        t1 = Tag(name="vip")
        session.add(t1)
        await session.flush()
        session.add(CRMEntryTag(crm_entry_id=entries[0].id, tag_id=t1.id))
        await session.commit()
        print("Seed complete.")

if __name__ == "__main__":
    asyncio.run(main())
