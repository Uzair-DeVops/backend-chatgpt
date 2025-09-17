"""
Conversation Title Controller
"""
from fastapi import HTTPException, Depends, Request
from sqlmodel import Session

from ..models.conversation_title_model import ConversationTitleRequest, ConversationTitleResponse
from ..services.conversation_title_agent import generate_conversation_title
from ....utils.database_dependency import get_database_session
from ....utils.my_logger import get_logger
from ...chat_management.models.conversation_model import ConversationCreate, Conversation
from ...chat_management.services.conversation_service import create_conversation, add_message_to_conversation
from ...chat_management.models.message_model import MessageCreate, Message

logger = get_logger("CONVERSATION_TITLE_CONTROLLER")


async def generate_conversation_title_controller(
    title_request: ConversationTitleRequest, 
    request: Request, 
    db: Session = Depends(get_database_session)
) -> ConversationTitleResponse:
    """
    Generate conversation title based on messages and create conversation in database
    
    Args:
        title_request: Request containing conversation messages and context
        request: FastAPI request object
        db: Database session
        
    Returns:
        ConversationTitleResponse: Generated title with conversation_id
    """
    try:
        logger.info(f"Generating conversation title for {len(title_request.messages)} messages")
        
        # Convert messages to the format expected by the service
        messages = [
            {"role": msg.role, "content": msg.content} 
            for msg in title_request.messages
        ]
        
        # Generate title using the service
        title = await generate_conversation_title(
            messages=messages,
            user_context=title_request.user_context
        )
        
        logger.info(f"Generated title: {title}")
        
        # Get user_id from context (injected by routes)
        user_id = title_request.user_context.get("user_id")
        if not user_id:
            raise ValueError("User ID not found in context")
        
        # Create conversation and messages in a single transaction
        conversation_data = ConversationCreate(
            title=title,
            user_id=user_id
        )
        
        # Create conversation without committing yet
        conversation = Conversation(
            title=conversation_data.title,
            user_id=conversation_data.user_id
        )
        db.add(conversation)
        db.flush()  # Get the ID without committing
        
        # Add all messages in bulk
        messages_to_add = []
        for message in title_request.messages:
            message_obj = Message(
                role=message.role,
                content=message.content,
                conversation_id=conversation.id
            )
            messages_to_add.append(message_obj)
        
        db.add_all(messages_to_add)
        db.commit()  # Single commit for everything
        db.refresh(conversation)
        
        logger.info(f"Created conversation {conversation.id} with {len(title_request.messages)} messages")
        
        return ConversationTitleResponse(
            title=title,
            success=True,
            conversation_id=conversation.id
        )
        
    except Exception as e:
        logger.error(f"Error generating conversation title: {str(e)}")
        return ConversationTitleResponse(
            title="",
            success=False,
            error_message=f"Error generating title: {str(e)}"
        )
