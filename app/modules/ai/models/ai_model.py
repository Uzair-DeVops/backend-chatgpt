"""
AI models for request and response
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any, List


class AIRequest(BaseModel):
    """AI request model"""
    user_input: str
    user_context: Optional[Dict[str, Any]] = None
    stream: bool = False  # New field to enable streaming


class AIResponse(BaseModel):
    """AI response model"""
    response: str
    success: bool = True
    error_message: Optional[str] = None


class AIStreamChunk(BaseModel):
    """AI streaming response chunk model"""
    chunk: str
    done: bool = False
    success: bool = True
    error_message: Optional[str] = None
