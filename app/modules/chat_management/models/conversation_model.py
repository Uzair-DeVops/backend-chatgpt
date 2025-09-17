"""
Conversation Database Model
"""
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .message_model import Message


class ConversationBase(SQLModel):
    title: str
    user_id: UUID = Field(foreign_key="users.id")
    is_active: bool = True


class Conversation(ConversationBase, table=True):
    __tablename__ = "conversation"
    
    id: Optional[UUID] = Field(default_factory=uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    messages: List["Message"] = Relationship(back_populates="conversation")


class ConversationCreate(SQLModel):
    title: str
    user_id: UUID


class ConversationResponse(SQLModel):
    id: UUID
    title: str
    user_id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
    message_count: Optional[int] = None
