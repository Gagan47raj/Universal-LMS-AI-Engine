"""
Pydantic schemas for chat API requests and responses.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Literal, Optional


class ChatRequest(BaseModel):
    """Request schema for chat completion."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=8000,
        description="User message to send to the model",
        examples=["Explain Dijkstra's algorithm"],
    )
    model: str | None = Field(
        default=None,
        description="Model to use (defaults to configured default model)",
        examples=["mistral"],
    )
    temperature: float | None = Field(
        default=None,
        ge=0.0,
        le=2.0,
        description="Sampling temperature (0.0 to 2.0)",
        examples=[0.7],
    )
    system_prompt: str | None = Field(
        default=None,
        description="Optional system prompt override",
        examples=["You are a coding tutor."],
    )
    conversation_id: str | None = Field(
        default=None,
        description="Optional conversation ID for persistence",
        examples=["conv_abc123"],
    )

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Message cannot be empty or whitespace only")
        return v.strip()


class ChatResponse(BaseModel):
    """Response schema for chat completion."""

    success: bool = Field(default=True, description="Whether the request succeeded")
    model: str = Field(description="Model used for the response")
    response: str = Field(description="Model's response text")
    usage: dict[str, int] | None = Field(
        default=None,
        description="Token usage statistics if available",
        examples=[{"prompt_tokens": 50, "completion_tokens": 120, "total_tokens": 170}],
    )
    conversation_id: str | None = Field(
        default=None,
        description="Conversation ID if persisted",
    )


class HealthResponse(BaseModel):
    """General health check response."""

    status: Literal["healthy", "degraded", "unhealthy"] = Field(
        description="Overall service health status"
    )
    service: str = Field(description="Service name")
    version: str = Field(description="Application version")
    environment: str = Field(description="Deployment environment")


class LLMHealthResponse(BaseModel):
    """LLM-specific health check response."""

    status: Literal["healthy", "unhealthy"] = Field(description="LLM service health")
    service: str = Field(default="ollama", description="LLM provider name")
    model: str = Field(description="Default model name")
    available_models: list[str] = Field(default_factory=list, description="List of available models")
    latency_ms: float | None = Field(default=None, description="Health check latency in milliseconds")
    error: str | None = Field(default=None, description="Error message if unhealthy")