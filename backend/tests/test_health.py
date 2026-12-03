"""
Tests for health check endpoints.
"""
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock


class TestHealthEndpoints:
    """Tests for /health and /health/llm endpoints."""

    @pytest.mark.asyncio
    async def test_root_health_check(self, async_client: AsyncClient):
        """Test basic application health check."""
        response = await async_client.get("/api/v1/health/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "universal-lms-ai"
        assert "version" in data
        assert "environment" in data

    @pytest.mark.asyncio
    async def test_llm_health_check_healthy(self, async_client: AsyncClient, mock_ollama_client):
        """Test LLM health check when Ollama is healthy."""
        mock_ollama_client.health_check.return_value = True
        mock_ollama_client.list_models.return_value = {
            "models": [
                {"name": "mistral:latest"},
                {"name": "nomic-embed-text:latest"},
            ]
        }

        response = await async_client.get("/api/v1/health/llm")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "ollama"
        assert data["model"] == "mistral"
        assert "mistral:latest" in data["available_models"]
        assert "nomic-embed-text:latest" in data["available_models"]
        assert data["latency_ms"] is not None
        assert data["error"] is None

    @pytest.mark.asyncio
    async def test_llm_health_check_unhealthy_connection(self, async_client: AsyncClient, mock_ollama_client):
        """Test LLM health check when Ollama connection fails."""
        mock_ollama_client.health_check.return_value = False

        response = await async_client.get("/api/v1/health/llm")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "unhealthy"
        assert data["service"] == "ollama"
        assert data["error"] is not None

    @pytest.mark.asyncio
    async def test_llm_health_check_exception(self, async_client: AsyncClient, mock_ollama_client):
        """Test LLM health check when an exception occurs."""
        mock_ollama_client.health_check.side_effect = Exception("Connection refused")

        response = await async_client.get("/api/v1/health/llm")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "unhealthy"
        assert "Connection refused" in data["error"]