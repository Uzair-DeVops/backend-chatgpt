"""
Conversation Management Service
"""
from typing import List, Optional, Union
from sqlmodel import Session, select
from datetime import datetime
from uuid import UUID

from ..models.conversation_model import Conversation, ConversationCreate, ConversationResponse
from ..models.message_model import Message, MessageCreate, MessageResponse
from ....utils.my_logger import get_logger

logger = get_logger("CONVERSATION_SERVICE")


def create_conversation(db: Session, conversation_data: ConversationCreate) -> ConversationResponse:
    """
    Create a new conversation.
    
    Args:
        db: Database session
        conversation_data: Conversation creation data
        
    Returns:
        ConversationResponse: Created conversation
    """
    try:
        logger.info(f"Creating conversation for user {conversation_data.user_id}")
        
        # Create conversation
        conversation = Conversation(
            title=conversation_data.title,
            user_id=conversation_data.user_id
        )
        
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
        logger.info(f"Created conversation {conversation.id} with title: {conversation.title}")
        
        return ConversationResponse(
            id=conversation.id,
            title=conversation.title,
            user_id=conversation.user_id,
            is_active=conversation.is_active,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            message_count=0
        )
        
    except Exception as e:
        logger.error(f"Error creating conversation: {str(e)}")
        db.rollback()
        raise e


def get_conversation(db: Session, conversation_id: Union[str, UUID], user_id: Union[str, UUID]) -> Optional[ConversationResponse]:
    """
    Get a conversation by ID for a specific user.
    
    Args:
        db: Database session
        conversation_id: Conversation ID
        user_id: User ID
        
    Returns:
        ConversationResponse: Conversation if found and belongs to user
    """
    try:
        logger.info(f"Getting conversation {conversation_id} for user {user_id}")
        
        # Convert string to UUID if needed
        conv_id = UUID(conversation_id) if isinstance(conversation_id, str) else conversation_id
        usr_id = UUID(user_id) if isinstance(user_id, str) else user_id
        
        statement = select(Conversation).where(
            Conversation.id == conv_id,
            Conversation.user_id == usr_id
        )
        conversation = db.exec(statement).first()
        
        if not conversation:
            logger.warning(f"Conversation {conversation_id} not found for user {user_id}")
            return None
        
        # Get message count
        message_count = len(conversation.messages) if conversation.messages else 0
        
        return ConversationResponse(
            id=conversation.id,
            title=conversation.title,
            user_id=conversation.user_id,
            is_active=conversation.is_active,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            message_count=message_count
        )
        
    except Exception as e:
        logger.error(f"Error getting conversation {conversation_id}: {str(e)}")
        raise e


def get_user_conversations(db: Session, user_id: str, limit: int = 50, offset: int = 0) -> List[ConversationResponse]:
    """
    Get all conversations for a user.
    
    Args:
        db: Database session
        user_id: User ID
        limit: Maximum number of conversations to return
        offset: Number of conversations to skip
        
    Returns:
        List[ConversationResponse]: List of user conversations
    """
    try:
        logger.info(f"Getting conversations for user {user_id} (limit: {limit}, offset: {offset})")
        
        statement = select(Conversation).where(
            Conversation.user_id == user_id,
            Conversation.is_active == True
        ).order_by(Conversation.updated_at.desc()).offset(offset).limit(limit)
        
        conversations = db.exec(statement).all()
        
        result = []
        for conversation in conversations:
            message_count = len(conversation.messages) if conversation.messages else 0
            
            result.append(ConversationResponse(
                id=conversation.id,
                title=conversation.title,
                user_id=conversation.user_id,
                is_active=conversation.is_active,
                created_at=conversation.created_at,
                updated_at=conversation.updated_at,
                message_count=message_count
            ))
        
        logger.info(f"Found {len(result)} conversations for user {user_id}")
        return result
        
    except Exception as e:
        logger.error(f"Error getting conversations for user {user_id}: {str(e)}")
        raise e


def update_conversation_title(db: Session, conversation_id: str, user_id: str, new_title: str) -> Optional[ConversationResponse]:
    """
    Update conversation title.
    
    Args:
        db: Database session
        conversation_id: Conversation ID
        user_id: User ID
        new_title: New title
        
    Returns:
        ConversationResponse: Updated conversation
    """
    try:
        logger.info(f"Updating conversation {conversation_id} title to: {new_title}")
        
        from uuid import UUID
        # Convert string IDs to UUID, but handle if they're already UUID objects
        conv_id = UUID(conversation_id) if isinstance(conversation_id, str) else conversation_id
        user_uuid = UUID(user_id) if isinstance(user_id, str) else user_id
        
        statement = select(Conversation).where(
            Conversation.id == conv_id,
            Conversation.user_id == user_uuid
        )
        conversation = db.exec(statement).first()
        
        if not conversation:
            logger.warning(f"Conversation {conversation_id} not found for user {user_id}")
            return None
        
        conversation.title = new_title
        conversation.updated_at = datetime.utcnow()
        
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
        # Get message count
        message_count = len(conversation.messages) if conversation.messages else 0
        
        logger.info(f"Updated conversation {conversation_id} title")
        
        return ConversationResponse(
            id=conversation.id,
            title=conversation.title,
            user_id=conversation.user_id,
            is_active=conversation.is_active,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            message_count=message_count
        )
        
    except Exception as e:
        logger.error(f"Error updating conversation {conversation_id}: {str(e)}")
        db.rollback()
        raise e


def delete_conversation(db: Session, conversation_id: str, user_id: str) -> bool:
    """
    Delete a conversation (soft delete by setting is_active to False).
    
    Args:
        db: Database session
        conversation_id: Conversation ID
        user_id: User ID
        
    Returns:
        bool: True if deleted successfully
    """
    try:
        logger.info(f"Deleting conversation {conversation_id} for user {user_id}")
        
        from uuid import UUID
        # Convert string IDs to UUID, but handle if they're already UUID objects
        conv_id = UUID(conversation_id) if isinstance(conversation_id, str) else conversation_id
        user_uuid = UUID(user_id) if isinstance(user_id, str) else user_id
        
        statement = select(Conversation).where(
            Conversation.id == conv_id,
            Conversation.user_id == user_uuid
        )
        conversation = db.exec(statement).first()
        
        if not conversation:
            logger.warning(f"Conversation {conversation_id} not found for user {user_id}")
            return False
        
        conversation.is_active = False
        conversation.updated_at = datetime.utcnow()
        
        db.add(conversation)
        db.commit()
        
        logger.info(f"Deleted conversation {conversation_id}")
        return True
        
    except Exception as e:
        logger.error(f"Error deleting conversation {conversation_id}: {str(e)}")
        db.rollback()
        raise e


def add_message_to_conversation(db: Session, message_data: MessageCreate) -> MessageResponse:
    """
    Add a message to a conversation.
    
    Args:
        db: Database session
        message_data: Message creation data
        
    Returns:
        MessageResponse: Created message
    """
    try:
        logger.info(f"Adding message to conversation {message_data.conversation_id}")
        
        # Verify conversation exists and is active
        statement = select(Conversation).where(
            Conversation.id == message_data.conversation_id,
            Conversation.is_active == True
        )
        conversation = db.exec(statement).first()
        
        if not conversation:
            raise ValueError(f"Conversation {message_data.conversation_id} not found or inactive")
        
        # Create message
        message = Message(
            role=message_data.role,
            content=message_data.content,
            conversation_id=message_data.conversation_id
        )
        
        db.add(message)
        
        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        db.add(conversation)
        
        db.commit()
        db.refresh(message)
        
        logger.info(f"Added message {message.id} to conversation {message_data.conversation_id}")
        
        return MessageResponse(
            id=message.id,
            role=message.role,
            content=message.content,
            conversation_id=message.conversation_id,
            created_at=message.created_at
        )
        
    except Exception as e:
        logger.error(f"Error adding message to conversation {message_data.conversation_id}: {str(e)}")
        db.rollback()
        raise e


def get_conversation_messages(db: Session, conversation_id: Union[str, UUID], user_id: Union[str, UUID], limit: int = 100, offset: int = 0) -> List[MessageResponse]:
    """
    Get messages for a conversation.
    
    Args:
        db: Database session
        conversation_id: Conversation ID
        user_id: User ID
        limit: Maximum number of messages to return
        offset: Number of messages to skip
        
    Returns:
        List[MessageResponse]: List of messages
    """
    try:
        logger.info(f"Getting messages for conversation {conversation_id}")
        
        # Convert string to UUID if needed
        conv_id = UUID(conversation_id) if isinstance(conversation_id, str) else conversation_id
        usr_id = UUID(user_id) if isinstance(user_id, str) else user_id
        
        # Verify conversation belongs to user
        statement = select(Conversation).where(
            Conversation.id == conv_id,
            Conversation.user_id == usr_id,
            Conversation.is_active == True
        )
        conversation = db.exec(statement).first()
        
        if not conversation:
            logger.warning(f"Conversation {conversation_id} not found for user {user_id}")
            return []
        
        # Get messages
        statement = select(Message).where(
            Message.conversation_id == conv_id
        ).order_by(Message.created_at.asc()).offset(offset).limit(limit)
        
        messages = db.exec(statement).all()
        
        result = []
        for message in messages:
            result.append(MessageResponse(
                id=message.id,
                role=message.role,
                content=message.content,
                conversation_id=message.conversation_id,
                created_at=message.created_at
            ))
        
        logger.info(f"Found {len(result)} messages for conversation {conversation_id}")
        return result
        
    except Exception as e:
        logger.error(f"Error getting messages for conversation {conversation_id}: {str(e)}")
        raise e
