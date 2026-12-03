"""
Integration Config model for external LMS connections.
"""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import Field
from app.models.base import BaseDocument, PyObjectId


class IntegrationType(str):
    """Integration type constants."""
    MOCK = "mock"
    REST_API = "rest_api"
    GRAPHQL = "graphql"
    MCP = "mcp"


class IntegrationConfig(BaseDocument):
    """Integration Config model."""

    config_id: str = Field(..., description="Unique config identifier")
    name: str = Field(..., description="Integration name")
    type: str = Field(..., description="Integration type")
    description: Optional[str] = Field(None, description="Integration description")
    base_url: Optional[str] = Field(None, description="Base URL for API integration")
    auth_config: Dict[str, Any] = Field(default_factory=dict, description="Authentication configuration")
    headers: Dict[str, str] = Field(default_factory=dict, description="Default headers")
    timeout_seconds: int = Field(default=30, description="Request timeout")
    is_active: bool = Field(default=True, description="Whether integration is active")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str, datetime: lambda v: v.isoformat()},
    }


class IntegrationConfigCreate(BaseDocument):
    """Schema for creating a new integration config."""

    config_id: str
    name: str
    type: str
    description: Optional[str] = None
    base_url: Optional[str] = None
    auth_config: Dict[str, Any] = Field(default_factory=dict)
    headers: Dict[str, str] = Field(default_factory=dict)
    timeout_seconds: int = 30
    is_active: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)


class IntegrationConfigUpdate(BaseModel):
    """Schema for updating an integration config."""

    name: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None
    base_url: Optional[str] = None
    auth_config: Optional[Dict[str, Any]] = None
    headers: Optional[Dict[str, str]] = None
    timeout_seconds: Optional[int] = None
    is_active: Optional[bool] = None
    metadata: Optional[Dict[str, Any]] = None

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str},
    }