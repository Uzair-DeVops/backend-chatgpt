"""
Message Database Model
"""
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .conversation_model import Conversation


class MessageBase(SQLModel):
    role: str  # "user" or "assistant"
    content: str = Field(max_length=None)  # Allow unlimited length for TEXT type
    conversation_id: UUID = Field(foreign_key="conversation.id")


class Message(MessageBase, table=True):
    __tablename__ = "message"
    
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    conversation: Optional["Conversation"] = Relationship(back_populates="messages")


class MessageCreate(SQLModel):
    role: str
    content: str
    conversation_id: UUID


class MessageResponse(SQLModel):
    id: UUID
    role: str
    content: str
    conversation_id: UUID
    created_at: datetime
