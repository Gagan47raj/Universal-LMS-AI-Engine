"""
Health check API routes.
"""
from fastapi import APIRouter, Depends
from app.core.config import settings
from app.core.database import health_check_mongodb
from app.schemas.chat import HealthResponse, LLMHealthResponse
from app.services.ai_service import AIService
from app.integrations.ollama.client import OllamaClient

router = APIRouter(prefix="/health", tags=["health"])


def get_ai_service() -> AIService:
    """Dependency to get AIService with OllamaClient."""
    # This will be overridden in main.py with the lifespan-managed client
    from app.main import get_ollama_client
    return AIService(get_ollama_client())


@router.get(
    "/",
    response_model=HealthResponse,
    summary="Application health check",
    description="Returns the overall health status of the application",
)
async def health_check() -> HealthResponse:
    """
    Basic application health check.
    Does not check external dependencies.
    """
    return HealthResponse(
        status="healthy",
        service=settings.app_name,
        version="1.0.0",
        environment=settings.app_env,
    )


@router.get(
    "/llm",
    response_model=LLMHealthResponse,
    summary="LLM service health check",
    description="Checks Ollama connectivity and lists available models",
)
async def llm_health_check(
    ai_service: AIService = Depends(get_ai_service),
) -> LLMHealthResponse:
    """
    LLM (Ollama) health check.
    Verifies connectivity and returns available models.
    """
    result = await ai_service.check_llm_health()
    return LLMHealthResponse(**result)


@router.get(
    "/mongodb",
    summary="MongoDB health check",
    description="Checks MongoDB connectivity",
)
async def mongodb_health_check():
    """
    MongoDB health check.
    Verifies database connectivity.
    """
    return await health_check_mongodb()