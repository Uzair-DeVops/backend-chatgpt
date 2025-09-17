import asyncio
from typing import Optional, Dict, Any, List
from agents import Agent, Runner, set_tracing_disabled, OpenAIChatCompletionsModel, AsyncOpenAI, SQLiteSession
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
    model="openai",
    openai_client=external_client
)



def create_dynamic_instructions(user_context: Optional[Dict[str, Any]] = None) -> str:
    """
    Create dynamic instructions that include ALL user context information.
    
    Args:
        user_context (Optional[Dict[str, Any]]): User context information
        
    Returns:
        str: Dynamic instructions for the AI agent with complete user context
    """
    base_instructions = """You are a helpful AI assistant that can answer questions, provide information, 
    and assist with various tasks. You should be informative, accurate, and helpful in your responses. 
    If you don't know something, say so clearly rather than making up information."""
    
    if not user_context:
        return base_instructions
    
    # Convert all user context to a comprehensive context section
    context_section = "USER CONTEXT:\n"
    context_section += "Use the following information about the user to personalize your responses:\n\n"
    
    # Add all user context information
    for key, value in user_context.items():
        if value is not None and value != "":
            if isinstance(value, (list, dict)):
                # Format complex data structures nicely
                if isinstance(value, list):
                    formatted_value = ", ".join(str(item) for item in value)
                else:
                    formatted_value = str(value)
            else:
                formatted_value = str(value)
            
            # Convert key to readable format
            readable_key = key.replace("_", " ").title()
            context_section += f"- {readable_key}: {formatted_value}\n"
    
    # Add simple behavioral instruction
    context_section += "\nIMPORTANT: Use all the above context information to provide personalized, relevant responses that match the user's needs, level, and preferences."
    
    # Combine everything
    full_instructions = f"{base_instructions}\n\n{context_section}"
    
    return full_instructions


def create_contextual_agent(user_context: Optional[Dict[str, Any]] = None) -> Agent:
    """
    Create a new agent with dynamic instructions based on user context.
    
    Args:
        user_context (Optional[Dict[str, Any]]): User context information
        
    Returns:
        Agent: Configured agent with dynamic instructions
    """
    dynamic_instructions = create_dynamic_instructions(user_context)
    
    return Agent(
        name="Contextual AI Assistant",
        instructions=dynamic_instructions,
        model=llm_model,
    )


async def get_ai_response_stream(user_input: str, user_context: Optional[Dict[str, Any]] = None):
    """
    Generate AI response stream (yields chunks as they come).
    
    Args:
        user_input (str): The user's question or input
        user_context (Optional[Dict[str, Any]]): Additional context about the user or conversation
        
    Yields:
        str: Chunks of the AI assistant's response
    """
    try:
        # Create contextual agent with dynamic instructions
        contextual_agent = create_contextual_agent(user_context)
        
        # Run the AI agent
        result: Runner = Runner.run_streamed(
            contextual_agent, 
            input=user_input, 
        )
        
        # Stream the response chunks
        async for event in result.stream_events():
            if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
                if event.data.delta:  # Only yield non-empty chunks
                    yield event.data.delta
        
    except Exception as e:
        yield f"Error generating response: {str(e)}"


