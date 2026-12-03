"""
Tests for chat completion endpoint.
"""
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock
from app.core.exceptions import (
    OllamaConnectionError,
    OllamaTimeoutError,
    OllamaResponseError,
)


class TestChatEndpoint:
    """Tests for POST /api/v1/chat endpoint."""

    @pytest.mark.asyncio
    async def test_chat_success(self, async_client: AsyncClient, mock_ollama_client):
        """Test successful chat completion."""
        mock_ollama_client.chat.return_value = {
            "model": "mistral",
            "message": {"role": "assistant", "content": "Dijkstra's algorithm finds the shortest path..."},
            "prompt_eval_count": 25,
            "eval_count": 80,
        }

        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Explain Dijkstra's algorithm"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["model"] == "mistral"
        assert "Dijkstra" in data["response"]
        assert data["usage"] is not None
        assert data["usage"]["prompt_tokens"] == 25
        assert data["usage"]["completion_tokens"] == 80
        assert data["usage"]["total_tokens"] == 105

    @pytest.mark.asyncio
    async def test_chat_with_custom_model(self, async_client: AsyncClient, mock_ollama_client):
        """Test chat with custom model parameter."""
        mock_ollama_client.chat.return_value = {
            "model": "mistral",
            "message": {"role": "assistant", "content": "Response"},
        }

        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Hello", "model": "mistral"},
        )

        assert response.status_code == 200
        # Verify the model was passed to the client
        call_args = mock_ollama_client.chat.call_args
        assert call_args.kwargs["model"] == "mistral"

    @pytest.mark.asyncio
    async def test_chat_with_temperature(self, async_client: AsyncClient, mock_ollama_client):
        """Test chat with temperature parameter."""
        mock_ollama_client.chat.return_value = {
            "model": "mistral",
            "message": {"role": "assistant", "content": "Response"},
        }

        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Hello", "temperature": 0.5},
        )

        assert response.status_code == 200
        call_args = mock_ollama_client.chat.call_args
        assert call_args.kwargs["options"]["temperature"] == 0.5

    @pytest.mark.asyncio
    async def test_chat_with_system_prompt(self, async_client: AsyncClient, mock_ollama_client):
        """Test chat with custom system prompt."""
        mock_ollama_client.chat.return_value = {
            "model": "mistral",
            "message": {"role": "assistant", "content": "Response"},
        }

        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Hello", "system_prompt": "You are a coding tutor."},
        )

        assert response.status_code == 200
        call_args = mock_ollama_client.chat.call_args
        messages = call_args.kwargs["messages"]
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == "You are a coding tutor."

    @pytest.mark.asyncio
    async def test_chat_empty_message_rejected(self, async_client: AsyncClient):
        """Test that empty message is rejected with 422."""
        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": ""},
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_chat_whitespace_message_rejected(self, async_client: AsyncClient):
        """Test that whitespace-only message is rejected."""
        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "   "},
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_chat_message_too_long_rejected(self, async_client: AsyncClient):
        """Test that message exceeding max length is rejected."""
        long_message = "x" * 8001
        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": long_message},
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_chat_invalid_temperature_rejected(self, async_client: AsyncClient):
        """Test that invalid temperature is rejected."""
        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Hello", "temperature": 3.0},
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_chat_connection_error(self, async_client: AsyncClient, mock_ollama_client):
        """Test chat when Ollama connection fails."""
        from httpx import ConnectError
        mock_ollama_client.chat.side_effect = ConnectError("Connection refused")

        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Hello"},
        )

        assert response.status_code == 503
        data = response.json()
        assert data["success"] is False
        assert data["error"]["code"] == "OLLAMA_CONNECTION_ERROR"

    @pytest.mark.asyncio
    async def test_chat_timeout_error(self, async_client: AsyncClient, mock_ollama_client):
        """Test chat when Ollama request times out."""
        from httpx import TimeoutException
        mock_ollama_client.chat.side_effect = TimeoutException("Request timed out")

        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Hello"},
        )

        assert response.status_code == 504
        data = response.json()
        assert data["success"] is False
        assert data["error"]["code"] == "OLLAMA_TIMEOUT"

    @pytest.mark.asyncio
    async def test_chat_http_error(self, async_client: AsyncClient, mock_ollama_client):
        """Test chat when Ollama returns HTTP error."""
        from httpx import HTTPStatusError, Response
        mock_response = Response(500, text="Internal Server Error")
        mock_ollama_client.chat.side_effect = HTTPStatusError(
            "500 Server Error", request=None, response=mock_response
        )

        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Hello"},
        )

        assert response.status_code == 502
        data = response.json()
        assert data["success"] is False
        assert data["error"]["code"] == "OLLAMA_RESPONSE_ERROR"

    @pytest.mark.asyncio
    async def test_chat_invalid_response_format(self, async_client: AsyncClient, mock_ollama_client):
        """Test chat when Ollama returns unexpected format."""
        mock_ollama_client.chat.return_value = {"unexpected": "format"}

        response = await async_client.post(
            "/api/v1/chat/",
            json={"message": "Hello"},
        )

        assert response.status_code == 502
        data = response.json()
        assert data["success"] is False
        assert data["error"]["code"] == "OLLAMA_RESPONSE_ERROR"