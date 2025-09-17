"""
AI Controller
"""
from fastapi import HTTPException, Depends, Request
from fastapi.responses import StreamingResponse
from sqlmodel import Session
import json

from ..models.ai_model import AIRequest, AIResponse, AIStreamChunk
from ..services.main_agent import get_ai_response_stream
from ....utils.database_dependency import get_database_session
from ....utils.my_logger import get_logger
from ...chat_management.models.message_model import MessageCreate
from ...chat_management.services.conversation_service import add_message_to_conversation, get_conversation_messages
from uuid import UUID

logger = get_logger("AI_CONTROLLER")


def enrich_user_context_with_conversation_history(user_context: dict, conversation_id: str, user_id: str, db: Session) -> dict:
    """
    Enrich user context with conversation history (from database)
    
    Args:
        user_context: Current user context
        conversation_id: ID of the conversation
        user_id: ID of the user
        db: Database session
        
    Returns:
        dict: Enriched user context with conversation history
    """
    try:
        if not user_context:
            user_context = {}
        
        # Get conversation history from database
        messages = get_conversation_messages(db, conversation_id, user_id, limit=50)
        
        if messages:
            # Format conversation history for the AI
            conversation_history = []
            for msg in messages:
                conversation_history.append({
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.created_at.isoformat()
                })
            
            user_context["conversation_history"] = conversation_history
            logger.info(f"Added {len(conversation_history)} messages to user context for conversation {conversation_id}")
        else:
            user_context["conversation_history"] = []
            logger.info(f"No conversation history found for conversation {conversation_id}")
            
    except Exception as e:
        logger.warning(f"Failed to fetch conversation history for {conversation_id}: {str(e)}")
        user_context["conversation_history"] = []
    
    return user_context


def enrich_user_context_with_temporary_history(user_context: dict) -> dict:
    """
    Enrich user context with temporary conversation history (from frontend)
    
    Args:
        user_context: Current user context (should contain temporary_messages from frontend)
        
    Returns:
        dict: Enriched user context with conversation history
    """
    try:
        if not user_context:
            user_context = {}
        
        # Get temporary messages from frontend (if provided)
        temporary_messages = user_context.get("temporary_messages", [])
        
        # Convert temporary messages to conversation_history format for AI
        conversation_history = []
        for msg in temporary_messages:
            conversation_history.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", ""),
                "timestamp": msg.get("timestamp", "now")
            })
        
        user_context["conversation_history"] = conversation_history
        logger.info(f"Added {len(conversation_history)} temporary messages to user context")
        
    except Exception as e:
        logger.warning(f"Failed to process temporary messages: {str(e)}")
        user_context["conversation_history"] = []
    
    return user_context


async def get_ai_response_controller(ai_request: AIRequest, request: Request, db: Session = Depends(get_database_session)):
    """
    Get AI response for user input with context (supports streaming)
    
    Args:
        ai_request: AI request containing user input and context
        request: FastAPI request object
        db: Database session
        
    Returns:
        AIResponse or StreamingResponse: AI response with generated text
    """
    try:
        logger.info(f"Processing AI request: {ai_request.user_input[:100]}...")
        
        # Get conversation_id and user_id from user_context if present
        conversation_id = ai_request.user_context.get("conversation_id") if ai_request.user_context else None
        user_id = ai_request.user_context.get("user_id") if ai_request.user_context else None
        
        # Enrich user context with conversation history
        if conversation_id and user_id:
            # Use database conversation history
            ai_request.user_context = enrich_user_context_with_conversation_history(
                ai_request.user_context, conversation_id, user_id, db
            )
        else:
            # Use temporary conversation history (from frontend)
            ai_request.user_context = enrich_user_context_with_temporary_history(
                ai_request.user_context
            )
        
        if ai_request.stream:
            # Return streaming response
            return StreamingResponse(
                generate_ai_stream(ai_request, conversation_id, db),
                media_type="application/json",
                headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
            )
        else:
            # Collect complete response from streaming
            response_parts = []
            async for chunk_text in get_ai_response_stream(
                user_input=ai_request.user_input,
                user_context=ai_request.user_context
            ):
                response_parts.append(chunk_text)
            
            response_text = ''.join(response_parts)
            logger.info("AI response generated successfully")
            
            # Note: AI response will be added to temporary history by frontend
            
            # Save messages to database if conversation_id exists
            if conversation_id:
                try:
                    # Save user message
                    user_message = MessageCreate(
                        role="user",
                        content=ai_request.user_input,
                        conversation_id=conversation_id
                    )
                    add_message_to_conversation(db, user_message)
                    
                    # Save AI response
                    ai_message = MessageCreate(
                        role="assistant",
                        content=response_text,
                        conversation_id=conversation_id
                    )
                    add_message_to_conversation(db, ai_message)
                    
                    logger.info(f"Saved messages to conversation {conversation_id}")
                except Exception as e:
                    logger.warning(f"Failed to save messages to conversation {conversation_id}: {str(e)}")
            
            return AIResponse(
                response=response_text,
                success=True
            )
        
    except Exception as e:
        logger.error(f"Error generating AI response: {str(e)}")
        if ai_request.stream:
            # Return error as stream chunk
            return StreamingResponse(
                generate_error_stream(str(e)),
                media_type="application/json"
            )
        else:
            return AIResponse(
                response="",
                success=False,
                error_message=f"Error generating response: {str(e)}"
            )


async def generate_ai_stream(ai_request: AIRequest, conversation_id: str = None, db: Session = None):
    """Generate streaming AI response chunks"""
    try:
        response_parts = []
        async for chunk_text in get_ai_response_stream(
            user_input=ai_request.user_input,
            user_context=ai_request.user_context
        ):
            response_parts.append(chunk_text)
            chunk = AIStreamChunk(chunk=chunk_text, done=False, success=True)
            yield f"data: {chunk.model_dump_json()}\n\n"
        
        response_text = ''.join(response_parts)
        
        # Note: AI response will be added to temporary history by frontend
        
        # Save messages to database if conversation_id exists
        if conversation_id and db:
            try:
                # Save user message
                user_message = MessageCreate(
                    role="user",
                    content=ai_request.user_input,
                    conversation_id=conversation_id
                )
                add_message_to_conversation(db, user_message)
                
                # Save AI response
                ai_message = MessageCreate(
                    role="assistant",
                    content=response_text,
                    conversation_id=conversation_id
                )
                add_message_to_conversation(db, ai_message)
                
                logger.info(f"Saved messages to conversation {conversation_id}")
            except Exception as e:
                logger.warning(f"Failed to save messages to conversation {conversation_id}: {str(e)}")
        
        # Send final done chunk
        final_chunk = AIStreamChunk(chunk="", done=True, success=True)
        yield f"data: {final_chunk.model_dump_json()}\n\n"
        
    except Exception as e:
        logger.error(f"Error in streaming: {str(e)}")
        error_chunk = AIStreamChunk(
            chunk="", 
            done=True, 
            success=False, 
            error_message=str(e)
        )
        yield f"data: {error_chunk.model_dump_json()}\n\n"


async def generate_error_stream(error_message: str):
    """Generate error stream chunk"""
    error_chunk = AIStreamChunk(
        chunk="", 
        done=True, 
        success=False, 
        error_message=error_message
    )
    yield f"data: {error_chunk.model_dump_json()}\n\n"
