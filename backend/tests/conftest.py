"""
Pytest configuration and fixtures.
"""
import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock
from httpx import AsyncClient, ASGITransport
from app.main import create_app
from app.integrations.ollama.client import OllamaClient
from app.core.database import init_mongodb, close_mongodb, get_database, _mongo_client, _database
from app.core.config import settings


@pytest.fixture(scope="session")
def app():
    """Create FastAPI app for testing."""
    return create_app()


@pytest_asyncio.fixture(scope="function", autouse=True)
async def mongodb_setup():
    """Initialize MongoDB for each test function with a test database."""
    # Override settings for test database
    original_db = settings.mongodb_database
    settings.mongodb_database = f"{original_db}_test"

    # Initialize MongoDB
    await init_mongodb()
    yield
    # Cleanup
    await close_mongodb()
    settings.mongodb_database = original_db


@pytest.fixture
async def async_client(app, mongodb_setup):
    """Async HTTP client for testing."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def mock_ollama_client():
    """Mock OllamaClient for unit tests."""
    client = MagicMock(spec=OllamaClient)
    client.chat = AsyncMock()
    client.list_models = AsyncMock()
    client.health_check = AsyncMock()
    return client


@pytest.fixture(autouse=True)
def override_ollama_client(mock_ollama_client, app):
    """Override the global Ollama client for tests."""
    import app.main as main_module
    original_client = main_module._ollama_client
    main_module._ollama_client = mock_ollama_client
    yield
    main_module._ollama_client = original_client