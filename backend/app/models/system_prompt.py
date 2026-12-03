"""
System Prompt model for configurable AI prompts.
"""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import Field
from app.models.base import BaseDocument, PyObjectId


class SystemPrompt(BaseDocument):
    """System Prompt model."""

    prompt_id: str = Field(..., description="Unique prompt identifier")
    name: str = Field(..., description="Prompt name")
    description: Optional[str] = Field(None, description="Prompt description")
    content: str = Field(..., description="Prompt content")
    version: str = Field(default="1.0.0", description="Prompt version")
    is_active: bool = Field(default=True, description="Whether prompt is active")
    is_default: bool = Field(default=False, description="Whether this is the default prompt for tenant")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str, datetime: lambda v: v.isoformat()},
    }


class SystemPromptCreate(BaseDocument):
    """Schema for creating a new system prompt."""

    prompt_id: str
    name: str
    description: Optional[str] = None
    content: str
    version: str = "1.0.0"
    is_active: bool = True
    is_default: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SystemPromptUpdate(BaseModel):
    """Schema for updating a system prompt."""

    name: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    version: Optional[str] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None
    metadata: Optional[Dict[str, Any]] = None

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str},
    }