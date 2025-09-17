"""
AI Routes
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from sqlmodel import Session

from ..models.ai_model import AIRequest, AIResponse, AIStreamChunk
from ..controllers.ai_controller import get_ai_response_controller
from ....utils.database_dependency import get_database_session
from ....utils.my_logger import get_logger
from ...login_signup.models.user_model import User
from ...login_signup.controllers.user_controller import get_current_user

logger = get_logger("AI_ROUTES")
router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/chat")
async def chat(
    ai_request: AIRequest, 
    request: Request, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_database_session)
):
    """
    Chat with AI assistant (requires authentication)
    Supports both regular and streaming responses based on 'stream' parameter
    
    Args:
        ai_request: Request containing user input, context, and stream flag
        request: FastAPI request object
        current_user: Authenticated user from JWT token
        db: Database session
        
    Returns:
        AIResponse or StreamingResponse: AI assistant response
    """
    try:
        logger.info(f"Received chat request from user: {current_user.username} ({request.client.host if request.client else 'unknown'}) - Stream: {ai_request.stream}")
        
        # Add user information to the context if not already provided
        if ai_request.user_context is None:
            ai_request.user_context = {}
        

        print(ai_request , "333333333333333333333333333333333")
        
        # Automatically include user information in context
        ai_request.user_context.update({
            "user_id": current_user.id,
            "username": current_user.username,
            "user_email": current_user.email,
            "user_full_name": current_user.full_name
        })
        
        return await get_ai_response_controller(ai_request, request, db)
        
    except Exception as e:
        logger.error(f"Error in chat endpoint for user {current_user.username}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")




