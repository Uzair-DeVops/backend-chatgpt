"""
Conversation Title Agent Service
"""
import asyncio
from typing import Optional, Dict, Any, List
from agents import Agent, Runner, set_tracing_disabled, OpenAIChatCompletionsModel, AsyncOpenAI
from openai.types.responses import ResponseTextDeltaEvent
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Disable tracing for cleaner output
set_tracing_disabled(True)


# OpenAI client configuration
external_client: AsyncOpenAI = AsyncOpenAI(
    api_key="L3g92SSpMD_I6mnr",
    base_url="https://text.pollinations.ai/openai",
)

# LLM model configuration
llm_model: OpenAIChatCompletionsModel = OpenAIChatCompletionsModel(
    model="deepseek-reasoning",
    openai_client=external_client
)


def create_conversation_title_agent() -> Agent:
    """
    Create a specialized agent for generating conversation titles.
    
    Returns:
        Agent: Configured agent for conversation title generation
    """
    title_instructions = """You are a conversation title generator. Your job is to create concise, descriptive titles for conversations between users and AI assistants.

Rules:
- Create titles that are 2-3 words long (maximum 3 words)
- Make them descriptive and specific to the conversation topic
- Use title case (capitalize important words)
- Avoid generic titles like "Chat" or "Conversation"
- Focus on the main topic or question discussed
- Keep it professional and clear

Examples:
- "Python Help"
- "Database Questions" 
- "Machine Learning"
- "Web Development"
- "Code Debugging"

You will receive a conversation between a user and an AI assistant. Analyze the conversation and generate an appropriate title.

Respond with ONLY the title, no additional text or explanation."""
    
    return Agent(
        name="Conversation Title Agent",
        instructions=title_instructions,
        model=llm_model,
    )


async def generate_conversation_title(messages: List[Dict[str, str]], user_context: Dict[str, Any] = None) -> str:
    """
    Generate a conversation title based on the conversation messages.
    
    Args:
        messages (List[Dict[str, str]]): List of conversation messages with 'role' and 'content'
        user_context (Dict[str, Any]): Additional user context
        
    Returns:
        str: Generated conversation title
    """
    try:
        # Create conversation title agent
        title_agent = create_conversation_title_agent()
        
        # Format conversation for the agent
        conversation_text = "Conversation:\n\n"
        for message in messages:
            role = message.get('role', 'unknown')
            content = message.get('content', '')
            conversation_text += f"{role.title()}: {content}\n\n"
        
        # Add user context if provided
        if user_context:
            context_info = "User Context:\n"
            for key, value in user_context.items():
                if value:
                    context_info += f"- {key}: {value}\n"
            conversation_text = f"{context_info}\n{conversation_text}"
        
        # Run the title generation
        result: Runner = Runner.run_streamed(
            title_agent, 
            input=conversation_text,
        )
        
        # Collect the title response
        title_parts = []
        async for event in result.stream_events():
            if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
                title_parts.append(event.data.delta)
        
        title = ''.join(title_parts).strip()
        
        # Clean up the title (remove quotes, extra whitespace, etc.)
        title = title.strip('"\'')
        title = ' '.join(title.split())  # Remove extra whitespace
        
        return title if title else "Conversation"
        
    except Exception as e:
        return f"Error generating title: {str(e)}"
