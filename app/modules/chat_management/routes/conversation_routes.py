"""
Conversation Routes
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, Query
from sqlmodel import Session

from ..models.conversation_model import ConversationCreate, ConversationResponse
from ..models.message_model import MessageCreate, MessageResponse
from ..controllers.conversation_controller import (
    create_conversation_controller,
    get_conversation_controller,
    get_user_conversations_controller,
    update_conversation_title_controller,
    delete_conversation_controller,
    get_conversation_messages_controller,
    add_message_controller
)
from ....utils.database_dependency import get_database_session
from ....utils.my_logger import get_logger
from ...login_signup.models.user_model import User
from ...login_signup.controllers.user_controller import get_current_user

logger = get_logger("CONVERSATION_ROUTES")
router = APIRouter(prefix="/conversations", tags=["Conversations"])


@router.post("/", response_model=ConversationResponse)
async def create_conversation_endpoint(
    conversation_data: ConversationCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session)
):
    """
    Create a new conversation (requires authentication)
    
    Args:
        conversation_data: Conversation creation data
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        
    Returns:
        ConversationResponse: Created conversation
    """
    try:
        logger.info(f"Received conversation creation request from user: {current_user.username}")
        
        # Set user_id from authenticated user
        conversation_data.user_id = current_user.id
        
        return await create_conversation_controller(conversation_data, request, db)
        
    except Exception as e:
        logger.error(f"Error in conversation creation endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/", response_model=List[ConversationResponse])
async def get_user_conversations_endpoint(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of conversations to return"),
    offset: int = Query(0, ge=0, description="Number of conversations to skip")
):
    """
    Get all conversations for the authenticated user (requires authentication)
    
    Args:
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        limit: Maximum number of conversations to return
        offset: Number of conversations to skip
        
    Returns:
        List[ConversationResponse]: List of user conversations
    """
    try:
        logger.info(f"Received conversations list request from user: {current_user.username}")
        
        return await get_user_conversations_controller(current_user.id, request, db, limit, offset)
        
    except Exception as e:
        logger.error(f"Error in conversations list endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation_endpoint(
    conversation_id: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session)
):
    """
    Get a specific conversation by ID (requires authentication)
    
    Args:
        conversation_id: Conversation ID
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        
    Returns:
        ConversationResponse: Conversation details
    """
    try:
        logger.info(f"Received conversation get request from user: {current_user.username} for conversation: {conversation_id}")
        
        return await get_conversation_controller(conversation_id, current_user.id, request, db)
        
    except Exception as e:
        logger.error(f"Error in conversation get endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.put("/{conversation_id}/title", response_model=ConversationResponse)
async def update_conversation_title_endpoint(
    conversation_id: str,
    request: Request,
    new_title: str = Query(..., description="New title for the conversation"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session)
):
    """
    Update conversation title (requires authentication)
    
    Args:
        conversation_id: Conversation ID
        new_title: New title for the conversation
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        
    Returns:
        ConversationResponse: Updated conversation
    """
    try:
        logger.info(f"Received conversation title update request from user: {current_user.username} for conversation: {conversation_id}")
        
        return await update_conversation_title_controller(conversation_id, current_user.id, new_title, request, db)
        
    except Exception as e:
        logger.error(f"Error in conversation title update endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.delete("/{conversation_id}")
async def delete_conversation_endpoint(
    conversation_id: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session)
):
    """
    Delete a conversation (requires authentication)
    
    Args:
        conversation_id: Conversation ID
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        
    Returns:
        dict: Success message
    """
    try:
        logger.info(f"Received conversation delete request from user: {current_user.username} for conversation: {conversation_id}")
        
        return await delete_conversation_controller(conversation_id, current_user.id, request, db)
        
    except Exception as e:
        logger.error(f"Error in conversation delete endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_conversation_messages_endpoint(
    conversation_id: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session),
    limit: int = Query(100, ge=1, le=500, description="Maximum number of messages to return"),
    offset: int = Query(0, ge=0, description="Number of messages to skip")
):
    """
    Get messages for a conversation (requires authentication)
    
    Args:
        conversation_id: Conversation ID
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        limit: Maximum number of messages to return
        offset: Number of messages to skip
        
    Returns:
        List[MessageResponse]: List of messages
    """
    try:
        logger.info(f"Received conversation messages request from user: {current_user.username} for conversation: {conversation_id}")
        
        return await get_conversation_messages_controller(conversation_id, current_user.id, request, db, limit, offset)
        
    except Exception as e:
        logger.error(f"Error in conversation messages endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/{conversation_id}/messages", response_model=MessageResponse)
async def add_message_endpoint(
    conversation_id: str,
    role: str,
    content: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session)
):
    """
    Add a message to a conversation (requires authentication)
    
    Args:
        conversation_id: Conversation ID
        role: Message role ("user" or "assistant")
        content: Message content
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        
    Returns:
        MessageResponse: Created message
    """
    try:
        logger.info(f"Received add message request from user: {current_user.username} for conversation: {conversation_id}")
        
        message_data = MessageCreate(
            role=role,
            content=content,
            conversation_id=conversation_id
        )
        
        return await add_message_controller(message_data, request, db)
        
    except Exception as e:
        logger.error(f"Error in add message endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

