"""
Custom exceptions for the application.
Provides structured error handling with consistent formats.
"""
from typing import Any
from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application exception with structured error response."""

    def __init__(
        self,
        status_code: int,
        error_code: str,
        message: str,
        details: dict[str, Any] | None = None,
    ):
        super().__init__(
            status_code=status_code,
            detail={
                "success": False,
                "error": {
                    "code": error_code,
                    "message": message,
                    "details": details or {},
                },
            },
        )


class OllamaConnectionError(AppException):
    """Raised when Ollama connection fails."""

    def __init__(self, message: str = "Failed to connect to Ollama service", details: dict[str, Any] | None = None):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="OLLAMA_CONNECTION_ERROR",
            message=message,
            details=details,
        )


class OllamaTimeoutError(AppException):
    """Raised when Ollama request times out."""

    def __init__(self, message: str = "Ollama request timed out", details: dict[str, Any] | None = None):
        super().__init__(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            error_code="OLLAMA_TIMEOUT",
            message=message,
            details=details,
        )


class OllamaResponseError(AppException):
    """Raised when Ollama returns an invalid or error response."""

    def __init__(self, message: str = "Invalid response from Ollama", details: dict[str, Any] | None = None):
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code="OLLAMA_RESPONSE_ERROR",
            message=message,
            details=details,
        )


class ValidationError(AppException):
    """Raised when request validation fails."""

    def __init__(self, message: str = "Validation error", details: dict[str, Any] | None = None):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
            message=message,
            details=details,
        )