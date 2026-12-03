"""
Conversation model for chat history persistence.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.base import BaseDocument, PyObjectId


class Conversation(BaseDocument):
    """Conversation model."""

    conversation_id: str = Field(..., description="Unique conversation identifier")
    user_id: str = Field(..., description="User who owns this conversation")
    title: Optional[str] = Field(None, description="Conversation title")
    model: str = Field(default="mistral", description="Model used for this conversation")
    system_prompt: Optional[str] = Field(None, description="System prompt for this conversation")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    message_count: int = Field(default=0, description="Total messages in conversation")
    last_message_at: Optional[datetime] = Field(None, description="Timestamp of last message")

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str, datetime: lambda v: v.isoformat()},
    }


class ConversationCreate(BaseDocument):
    """Schema for creating a new conversation."""

    conversation_id: str
    user_id: str
    title: Optional[str] = None
    model: str = "mistral"
    system_prompt: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ConversationUpdate(BaseModel):
    """Schema for updating a conversation."""

    title: Optional[str] = None
    model: Optional[str] = None
    system_prompt: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str},
    }


class ConversationListItem(BaseModel):
    """Lightweight conversation representation for listings."""

    conversation_id: str
    title: Optional[str]
    model: str
    message_count: int
    last_message_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime