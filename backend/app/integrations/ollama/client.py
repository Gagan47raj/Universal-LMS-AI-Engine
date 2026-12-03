"""
Ollama HTTP client for async communication with the Ollama API.
Uses a shared httpx.AsyncClient managed by FastAPI lifespan.
"""
import httpx
from typing import Any

from app.core.config import settings


class OllamaClient:
    """
    Async HTTP client for Ollama API.
    Designed to be instantiated once and reused across requests.
    """

    def __init__(self, client: httpx.AsyncClient | None = None):
        self._client = client
        self._owns_client = client is None

    async def __aenter__(self) -> "OllamaClient":
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=settings.ollama_api_url,
                timeout=httpx.Timeout(settings.ollama_timeout_seconds),
            )
            self._owns_client = True
        return self

    async def __aexit__(self, *args: Any) -> None:
        if self._owns_client and self._client is not None:
            await self._client.aclose()
            self._client = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            raise RuntimeError("OllamaClient not initialized. Use async context manager.")
        return self._client

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        stream: bool = False,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Send a chat completion request to Ollama.

        Args:
            model: Model name (e.g., "mistral")
            messages: List of message dicts with "role" and "content"
            stream: Whether to stream the response
            options: Additional model options (temperature, etc.)

        Returns:
            Ollama API response as dict

        Raises:
            httpx.HTTPStatusError: On non-2xx response
            httpx.TimeoutException: On timeout
            httpx.RequestError: On connection error
        """
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
        }
        if options:
            payload["options"] = options

        response = await self.client.post("/api/chat", json=payload)
        response.raise_for_status()
        return response.json()

    async def list_models(self) -> dict[str, Any]:
        """
        List available models from Ollama.

        Returns:
            Ollama /api/tags response

        Raises:
            httpx.HTTPStatusError: On non-2xx response
            httpx.TimeoutException: On timeout
            httpx.RequestError: On connection error
        """
        response = await self.client.get("/api/tags")
        response.raise_for_status()
        return response.json()

    async def health_check(self) -> bool:
        """
        Check if Ollama is reachable and responding.

        Returns:
            True if healthy, False otherwise
        """
        try:
            response = await self.client.get("/api/tags", timeout=5.0)
            return response.status_code == 200
        except Exception:
            return False