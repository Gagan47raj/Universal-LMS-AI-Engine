"""
Application configuration using Pydantic Settings.
All environment variables are defined here with defaults.
"""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "universal-lms-ai"
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_default_model: str = "mistral"
    ollama_timeout_seconds: int = 120
    ollama_max_retries: int = 3

    # MongoDB
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "universal_lms_ai"
    mongodb_max_pool_size: int = 10
    mongodb_min_pool_size: int = 1
    mongodb_connect_timeout_ms: int = 5000
    mongodb_server_selection_timeout_ms: int = 5000

    # System Prompt
    default_system_prompt: str = (
        "You are a helpful AI assistant for educational purposes. "
        "Provide clear, accurate, and concise explanations."
    )

    @property
    def ollama_api_url(self) -> str:
        """Full Ollama API base URL."""
        return self.ollama_base_url.rstrip("/")

    @property
    def ollama_chat_url(self) -> str:
        """Ollama chat completion endpoint."""
        return f"{self.ollama_api_url}/api/chat"

    @property
    def ollama_tags_url(self) -> str:
        """Ollama tags (model list) endpoint."""
        return f"{self.ollama_api_url}/api/tags"


settings = Settings()