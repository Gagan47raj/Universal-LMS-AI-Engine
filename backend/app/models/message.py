"""
Message model for individual chat messages.
"""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import Field
from app.models.base import BaseDocument, PyObjectId


class MessageRole(str):
    """Message role constants."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(BaseDocument):
    """Message model."""

    message_id: str = Field(..., description="Unique message identifier")
    conversation_id: str = Field(..., description="Parent conversation ID")
    role: str = Field(..., description="Message role (user/assistant/system)")
    content: str = Field(..., description="Message content")
    model: Optional[str] = Field(None, description="Model that generated this message")
    tokens: Optional[Dict[str, int]] = Field(None, description="Token usage (prompt, completion, total)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str, datetime: lambda v: v.isoformat()},
    }


class MessageCreate(BaseDocument):
    """Schema for creating a new message."""

    message_id: str
    conversation_id: str
    role: str
    content: str
    model: Optional[str] = None
    tokens: Optional[Dict[str, int]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)