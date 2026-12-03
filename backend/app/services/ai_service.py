"""
AI Service - Business logic for chat completions.
Separates orchestration from HTTP concerns.
"""
import time
import logging
from typing import Any

import httpx
from app.core.config import settings
from app.core.exceptions import (
    OllamaConnectionError,
    OllamaTimeoutError,
    OllamaResponseError,
)
from app.integrations.ollama.client import OllamaClient
from app.schemas.chat import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)


class AIService:
    """Service for handling AI chat completions."""

    def __init__(self, ollama_client: OllamaClient):
        self._client = ollama_client

    async def chat_completion(self, request: ChatRequest) -> ChatResponse:
        """
        Generate a chat completion using Ollama.

        Args:
            request: Validated chat request

        Returns:
            ChatResponse with model output

        Raises:
            OllamaConnectionError: If Ollama is unreachable
            OllamaTimeoutError: If request times out
            OllamaResponseError: If response is invalid
        """
        model = request.model or settings.ollama_default_model
        system_prompt = request.system_prompt or settings.default_system_prompt

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": request.message},
        ]

        options: dict[str, Any] = {}
        if request.temperature is not None:
            options["temperature"] = request.temperature

        start_time = time.perf_counter()

        try:
            response = await self._client.chat(
                model=model,
                messages=messages,
                options=options if options else None,
            )
        except httpx.ConnectError as e:
            logger.error("Ollama connection failed: %s", e)
            raise OllamaConnectionError(details={"original_error": str(e)}) from e
        except httpx.TimeoutException as e:
            logger.error("Ollama request timed out: %s", e)
            raise OllamaTimeoutError(details={"original_error": str(e)}) from e
        except httpx.HTTPStatusError as e:
            logger.error("Ollama returned error status: %s - %s", e.response.status_code, e.response.text)
            raise OllamaResponseError(
                message=f"Ollama returned {e.response.status_code}",
                details={"status_code": e.response.status_code, "response": e.response.text},
            ) from e
        except Exception as e:
            logger.exception("Unexpected error during Ollama chat: %s", e)
            raise OllamaResponseError(details={"original_error": str(e)}) from e

        latency_ms = (time.perf_counter() - start_time) * 1000

        # Extract response content from Ollama format
        try:
            content = response["message"]["content"]
            model_name = response.get("model", model)
        except (KeyError, TypeError) as e:
            logger.error("Invalid Ollama response format: %s", response)
            raise OllamaResponseError(
                message="Invalid response format from Ollama",
                details={"response": response},
            ) from e

        # Extract usage if available (Ollama may not always provide it)
        usage = None
        if "prompt_eval_count" in response and "eval_count" in response:
            usage = {
                "prompt_tokens": response.get("prompt_eval_count", 0),
                "completion_tokens": response.get("eval_count", 0),
                "total_tokens": response.get("prompt_eval_count", 0) + response.get("eval_count", 0),
            }

        logger.info("Chat completion successful: model=%s, latency=%.2fms", model_name, latency_ms)

        return ChatResponse(
            success=True,
            model=model_name,
            response=content,
            usage=usage,
        )

    async def check_llm_health(self) -> dict[str, Any]:
        """
        Check Ollama health and list available models.

        Returns:
            Health check result dict
        """
        start_time = time.perf_counter()

        try:
            is_healthy = await self._client.health_check()
            latency_ms = (time.perf_counter() - start_time) * 1000

            if not is_healthy:
                return {
                    "status": "unhealthy",
                    "service": "ollama",
                    "model": settings.ollama_default_model,
                    "available_models": [],
                    "latency_ms": latency_ms,
                    "error": "Ollama health check failed",
                }

            # Get available models
            models_data = await self._client.list_models()
            available_models = [
                model["name"] for model in models_data.get("models", [])
            ]

            return {
                "status": "healthy",
                "service": "ollama",
                "model": settings.ollama_default_model,
                "available_models": available_models,
                "latency_ms": latency_ms,
                "error": None,
            }

        except httpx.ConnectError as e:
            latency_ms = (time.perf_counter() - start_time) * 1000
            logger.error("Ollama health check connection failed: %s", e)
            return {
                "status": "unhealthy",
                "service": "ollama",
                "model": settings.ollama_default_model,
                "available_models": [],
                "latency_ms": latency_ms,
                "error": f"Connection failed: {e}",
            }
        except httpx.TimeoutException as e:
            latency_ms = (time.perf_counter() - start_time) * 1000
            logger.error("Ollama health check timed out: %s", e)
            return {
                "status": "unhealthy",
                "service": "ollama",
                "model": settings.ollama_default_model,
                "available_models": [],
                "latency_ms": latency_ms,
                "error": f"Timeout: {e}",
            }
        except Exception as e:
            latency_ms = (time.perf_counter() - start_time) * 1000
            logger.exception("Unexpected error during LLM health check: %s", e)
            return {
                "status": "unhealthy",
                "service": "ollama",
                "model": settings.ollama_default_model,
                "available_models": [],
                "latency_ms": latency_ms,
                "error": str(e),
            }