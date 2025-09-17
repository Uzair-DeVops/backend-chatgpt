"""
Conversation Title Routes
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlmodel import Session

from ..models.conversation_title_model import ConversationTitleRequest, ConversationTitleResponse
from ..controllers.conversation_title_controller import generate_conversation_title_controller
from ....utils.database_dependency import get_database_session
from ....utils.my_logger import get_logger
from ...login_signup.models.user_model import User
from ...login_signup.controllers.user_controller import get_current_user

logger = get_logger("CONVERSATION_TITLE_ROUTES")
router = APIRouter(prefix="/conversation-title", tags=["Conversation Title"])


@router.post("/generate", response_model=ConversationTitleResponse)
async def generate_conversation_title_endpoint(
    title_request: ConversationTitleRequest, 
    request: Request, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session)
):
    """
    Generate a conversation title based on chat messages (requires authentication)
    
    Args:
        title_request: Request containing conversation messages and context
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        
    Returns:
        ConversationTitleResponse: Generated conversation title
    """
    try:
        logger.info(f"Received conversation title request from user: {current_user.username} ({request.client.host if request.client else 'unknown'})")
        
        # Add user information to the context if not already provided
        if not title_request.user_context:
            title_request.user_context = {}
        
        # Automatically include user information in context
        title_request.user_context.update({
            "user_id": current_user.id,
            "username": current_user.username,
            "user_email": current_user.email,
            "user_full_name": current_user.full_name
        })
        
        return await generate_conversation_title_controller(title_request, request, db)
        
    except Exception as e:
        logger.error(f"Error in conversation title endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
