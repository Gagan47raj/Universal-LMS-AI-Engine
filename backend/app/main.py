"""
Main FastAPI application entry point.
Configures lifespan, middleware, routes, and dependency injection.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.database import init_mongodb, close_mongodb, mongodb_lifespan
from app.integrations.ollama.client import OllamaClient
from app.api.routes import health, chat

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Global Ollama client instance (managed by lifespan)
_ollama_client: OllamaClient | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Initializes shared resources on startup, cleans up on shutdown.
    """
    global _ollama_client

    # Startup
    logger.info("Starting %s in %s mode", settings.app_name, settings.app_env)
    logger.info("Ollama URL: %s", settings.ollama_api_url)
    logger.info("Default model: %s", settings.ollama_default_model)

    # Initialize MongoDB
    await init_mongodb()

    _ollama_client = OllamaClient()
    await _ollama_client.__aenter__()

    # Verify Ollama connectivity on startup (non-blocking)
    try:
        healthy = await _ollama_client.health_check()
        if healthy:
            logger.info("Ollama connection verified")
        else:
            logger.warning("Ollama health check failed on startup")
    except Exception as e:
        logger.warning("Could not verify Ollama on startup: %s", e)

    yield

    # Shutdown
    logger.info("Shutting down %s", settings.app_name)
    if _ollama_client:
        await _ollama_client.__aexit__(None, None, None)
        _ollama_client = None

    # Close MongoDB
    await close_mongodb()


def get_ollama_client() -> OllamaClient:
    """Get the global Ollama client instance."""
    if _ollama_client is None:
        raise RuntimeError("Ollama client not initialized. Application may not have started correctly.")
    return _ollama_client


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        description="Universal LMS AI Engine - API-first AI platform for educational integrations",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # CORS middleware for frontend integration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handler for custom AppExceptions
    @app.exception_handler(AppException)
    async def app_exception_handler(request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.detail,
        )

    # Root endpoint
    @app.get("/", include_in_schema=False)
    async def root():
        return {
            "service": settings.app_name,
            "version": "1.0.0",
            "status": "running",
            "docs": "/docs",
            "health": "/health",
            "api": "/api/v1",
        }

    # Include routers with version prefix
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(chat.router, prefix="/api/v1")

    return app


app = create_app()