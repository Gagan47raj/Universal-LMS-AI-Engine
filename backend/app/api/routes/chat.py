"""
Chat API routes.
"""
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai_service import AIService
from app.integrations.ollama.client import OllamaClient
from app.repositories.conversation import ConversationRepository
from app.repositories.message import MessageRepository
from app.models.message import MessageCreate, MessageRole
from app.core.database import get_database
from app.core.exceptions import (
    OllamaConnectionError,
    OllamaTimeoutError,
    OllamaResponseError,
)

router = APIRouter(prefix="/chat", tags=["chat"])


def get_ai_service() -> AIService:
    """Dependency to get AIService with OllamaClient."""
    from app.main import get_ollama_client
    return AIService(get_ollama_client())


def get_conversation_repo() -> ConversationRepository:
    """Dependency to get ConversationRepository."""
    return ConversationRepository(get_database())


def get_message_repo() -> MessageRepository:
    """Dependency to get MessageRepository."""
    return MessageRepository(get_database())


@router.post(
    "/",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Chat completion",
    description="Send a message to the AI model and get a response",
    responses={
        200: {"description": "Successful response"},
        422: {"description": "Validation error"},
        502: {"description": "Invalid response from Ollama"},
        503: {"description": "Ollama service unavailable"},
        504: {"description": "Ollama request timeout"},
    },
)
async def chat_completion(
    request: ChatRequest,
    ai_service: AIService = Depends(get_ai_service),
    conv_repo: ConversationRepository = Depends(get_conversation_repo),
    msg_repo: MessageRepository = Depends(get_message_repo),
) -> ChatResponse:
    """
    Generate a chat completion with optional conversation persistence.

    - **message**: The user's message (required, 1-8000 chars)
    - **model**: Optional model override (defaults to configured model)
    - **temperature**: Optional sampling temperature 0.0-2.0
    - **system_prompt**: Optional system prompt override
    - **conversation_id**: Optional conversation ID for persistence
    """
    # Use a default tenant for now (will be replaced with auth in Phase 7)
    tenant_id = "default"

    conversation_id = request.conversation_id

    # Create conversation if not provided
    if not conversation_id:
        conversation_id = f"conv_{uuid.uuid4().hex[:12]}"
        from app.models.conversation import ConversationCreate
        conv_create = ConversationCreate(
            conversation_id=conversation_id,
            tenant_id=tenant_id,
            user_id="anonymous",
            model=request.model or "mistral",
            system_prompt=request.system_prompt,
        )
        await conv_repo.create_conversation(conv_create)

    # Save user message
    user_msg = MessageCreate(
        message_id=f"msg_{uuid.uuid4().hex[:12]}",
        tenant_id=tenant_id,
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=request.message,
    )
    await msg_repo.create_message(user_msg)

    try:
        # Get AI response
        response = await ai_service.chat_completion(request)

        # Save assistant message
        assistant_msg = MessageCreate(
            message_id=f"msg_{uuid.uuid4().hex[:12]}",
            tenant_id=tenant_id,
            conversation_id=conversation_id,
            role=MessageRole.ASSISTANT,
            content=response.response,
            model=response.model,
            tokens=response.usage,
        )
        await msg_repo.create_message(assistant_msg)

        # Update conversation message count
        await conv_repo.increment_message_count(tenant_id, conversation_id)

        # Return response with conversation_id
        return ChatResponse(
            success=response.success,
            model=response.model,
            response=response.response,
            usage=response.usage,
            conversation_id=conversation_id,
        )

    except OllamaConnectionError:
        raise
    except OllamaTimeoutError:
        raise
    except OllamaResponseError:
        raise
    except Exception as e:
        # Catch-all for unexpected errors - don't leak internal details
        import logging
        logger = logging.getLogger(__name__)
        logger.exception("Unexpected error in chat_completion: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred",
                    "details": {"error": str(e)},
                },
            },
        ) from e