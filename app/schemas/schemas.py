from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel

MemberType = Literal["member", "non_member", "guest"]

class TagOut(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True

class CRMEntryBase(BaseModel):
    email: Optional[str] = None
    display_name: Optional[str] = None
    member_type: Optional[MemberType] = "guest"
    notes: Optional[str] = None

class CRMEntryCreate(CRMEntryBase): pass
class CRMEntryUpdate(CRMEntryBase): pass

class CRMEntryOut(CRMEntryBase):
    id: int
    user_id: Optional[int] = None
    tags: list[TagOut] = []
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class ChatOut(BaseModel):
    id: int
    crm_entry_id: Optional[int] = None
    user_id: Optional[int] = None
    started_at: datetime
    last_message_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    sender: str
    content: str

class MessageOut(BaseModel):
    id: int
    sender: str
    content: str
    created_at: datetime
    class Config:
        from_attributes = True
