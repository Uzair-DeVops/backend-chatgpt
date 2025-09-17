"""
Conversation Title models
"""
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from uuid import UUID


class ConversationMessage(BaseModel):
    """Single conversation message"""
    role: str  # "user" or "assistant"
    content: str


class ConversationTitleRequest(BaseModel):
    """Request model for generating conversation titles"""
    messages: List[ConversationMessage]
    user_context: Dict[str, Any] = {}


class ConversationTitleResponse(BaseModel):
    """Response model for conversation title"""
    title: str
    success: bool = True
    error_message: str = None
    conversation_id: Optional[UUID] = None
