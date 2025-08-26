from datetime import datetime
from typing import Optional
from sqlalchemy import ForeignKey, String, Text, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class User(Base):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(64), unique=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    display_name: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    member_type: Mapped[str] = mapped_column(String(32), default="guest", index=True)
    crm_entries: Mapped[list["CRMEntry"]] = relationship(back_populates="user")
    chats: Mapped[list["Chat"]] = relationship(back_populates="user")

class Tag(Base):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    crm_entries: Mapped[list["CRMEntryTag"]] = relationship(back_populates="tag")

class CRMEntry(Base):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("user.id", ondelete="SET NULL"), nullable=True, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    display_name: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    member_type: Mapped[str] = mapped_column(String(32), default="guest", index=True)
    notes: Mapped[Optional[str]] = mapped_column(Text())
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user: Mapped[Optional["User"]] = relationship(back_populates="crm_entries")
    tags: Mapped[list["CRMEntryTag"]] = relationship(back_populates="crm_entry", cascade="all, delete-orphan")
    chats: Mapped[list["Chat"]] = relationship(back_populates="crm_entry")

class CRMEntryTag(Base):
    __tablename__ = "crm_entry_tag"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    crm_entry_id: Mapped[int] = mapped_column(ForeignKey("crmentry.id", ondelete="CASCADE"))
    tag_id: Mapped[int] = mapped_column(ForeignKey("tag.id", ondelete="CASCADE"))
    UniqueConstraint("crm_entry_id", "tag_id", name="uq_crm_entry_tag")
    crm_entry: Mapped["CRMEntry"] = relationship(back_populates="tags")
    tag: Mapped["Tag"] = relationship(back_populates="crm_entries")

class Chat(Base):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    crm_entry_id: Mapped[Optional[int]] = mapped_column(ForeignKey("crmentry.id", ondelete="SET NULL"), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_message_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    user: Mapped[Optional["User"]] = relationship(back_populates="chats")
    crm_entry: Mapped[Optional["CRMEntry"]] = relationship(back_populates="chats")
    messages: Mapped[list["Message"]] = relationship(back_populates="chat", cascade="all, delete-orphan")

class Message(Base):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chat.id", ondelete="CASCADE"), index=True)
    sender: Mapped[str] = mapped_column(String(32))
    content: Mapped[str] = mapped_column(Text())
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    chat: Mapped["Chat"] = relationship(back_populates="messages")
