"""
Chat API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai_service import AIService
from app.integrations.ollama.client import OllamaClient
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
) -> ChatResponse:
    """
    Generate a chat completion.

    - **message**: The user's message (required, 1-8000 chars)
    - **model**: Optional model override (defaults to configured model)
    - **temperature**: Optional sampling temperature 0.0-2.0
    - **system_prompt**: Optional system prompt override
    """
    try:
        return await ai_service.chat_completion(request)
    except OllamaConnectionError:
        raise
    except OllamaTimeoutError:
        raise
    except OllamaResponseError:
        raise
    except Exception as e:
        # Catch-all for unexpected errors - don't leak internal details
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred",
                    "details": {},
                },
            },
        ) from e