"""
Conversation Controller
"""
from typing import List, Optional
from fastapi import HTTPException, Depends, Request
from sqlmodel import Session

from ..models.conversation_model import ConversationCreate, ConversationResponse
from ..models.message_model import MessageCreate, MessageResponse
from ..services.conversation_service import (
    create_conversation,
    get_conversation,
    get_user_conversations,
    update_conversation_title,
    delete_conversation,
    add_message_to_conversation,
    get_conversation_messages
)
from ....utils.database_dependency import get_database_session
from ....utils.my_logger import get_logger

logger = get_logger("CONVERSATION_CONTROLLER")


async def create_conversation_controller(
    conversation_data: ConversationCreate,
    request: Request,
    db: Session = Depends(get_database_session)
) -> ConversationResponse:
    """
    Create a new conversation.
    
    Args:
        conversation_data: Conversation creation data
        request: FastAPI request object
        db: Database session
        
    Returns:
        ConversationResponse: Created conversation
    """
    try:
        logger.info(f"Creating conversation with title: {conversation_data.title}")
        
        conversation = create_conversation(db, conversation_data)
        
        logger.info(f"Successfully created conversation {conversation.id}")
        return conversation
        
    except Exception as e:
        logger.error(f"Error creating conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error creating conversation: {str(e)}")


async def get_conversation_controller(
    conversation_id: str,
    user_id: str,
    request: Request,
    db: Session = Depends(get_database_session)
) -> ConversationResponse:
    """
    Get a conversation by ID.
    
    Args:
        conversation_id: Conversation ID
        user_id: User ID
        request: FastAPI request object
        db: Database session
        
    Returns:
        ConversationResponse: Conversation details
    """
    try:
        logger.info(f"Getting conversation {conversation_id} for user {user_id}")
        
        conversation = get_conversation(db, conversation_id, user_id)
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return conversation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation {conversation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting conversation: {str(e)}")


async def get_user_conversations_controller(
    user_id: str,
    request: Request,
    db: Session = Depends(get_database_session),
    limit: int = 50,
    offset: int = 0
) -> List[ConversationResponse]:
    """
    Get all conversations for a user.
    
    Args:
        user_id: User ID
        request: FastAPI request object
        db: Database session
        limit: Maximum number of conversations to return
        offset: Number of conversations to skip
        
    Returns:
        List[ConversationResponse]: List of user conversations
    """
    try:
        logger.info(f"Getting conversations for user {user_id}")
        
        conversations = get_user_conversations(db, user_id, limit, offset)
        
        return conversations
        
    except Exception as e:
        logger.error(f"Error getting conversations for user {user_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting conversations: {str(e)}")


async def update_conversation_title_controller(
    conversation_id: str,
    user_id: str,
    new_title: str,
    request: Request,
    db: Session = Depends(get_database_session)
) -> ConversationResponse:
    """
    Update conversation title.
    
    Args:
        conversation_id: Conversation ID
        user_id: User ID
        new_title: New title
        request: FastAPI request object
        db: Database session
        
    Returns:
        ConversationResponse: Updated conversation
    """
    try:
        logger.info(f"Updating conversation {conversation_id} title to: {new_title}")
        
        conversation = update_conversation_title(db, conversation_id, user_id, new_title)
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return conversation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating conversation {conversation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating conversation: {str(e)}")


async def delete_conversation_controller(
    conversation_id: str,
    user_id: str,
    request: Request,
    db: Session = Depends(get_database_session)
) -> dict:
    """
    Delete a conversation.
    
    Args:
        conversation_id: Conversation ID
        user_id: User ID
        request: FastAPI request object
        db: Database session
        
    Returns:
        dict: Success message
    """
    try:
        logger.info(f"Deleting conversation {conversation_id} for user {user_id}")
        
        success = delete_conversation(db, conversation_id, user_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {"message": "Conversation deleted successfully", "success": True}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation {conversation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting conversation: {str(e)}")


async def get_conversation_messages_controller(
    conversation_id: str,
    user_id: str,
    request: Request,
    db: Session = Depends(get_database_session),
    limit: int = 100,
    offset: int = 0
) -> List[MessageResponse]:
    """
    Get messages for a conversation.
    
    Args:
        conversation_id: Conversation ID
        user_id: User ID
        request: FastAPI request object
        db: Database session
        limit: Maximum number of messages to return
        offset: Number of messages to skip
        
    Returns:
        List[MessageResponse]: List of messages
    """
    try:
        logger.info(f"Getting messages for conversation {conversation_id}")
        
        messages = get_conversation_messages(db, conversation_id, user_id, limit, offset)
        
        return messages
        
    except Exception as e:
        logger.error(f"Error getting messages for conversation {conversation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting messages: {str(e)}")


async def add_message_controller(
    message_data: MessageCreate,
    request: Request,
    db: Session = Depends(get_database_session)
) -> MessageResponse:
    """
    Add a message to a conversation.
    
    Args:
        message_data: Message creation data
        request: FastAPI request object
        db: Database session
        
    Returns:
        MessageResponse: Created message
    """
    try:
        logger.info(f"Adding message to conversation {message_data.conversation_id}")
        
        message = add_message_to_conversation(db, message_data)
        
        return message
        
    except ValueError as e:
        logger.warning(f"Invalid request: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error adding message: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error adding message: {str(e)}")

