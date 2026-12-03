"""
Tenant model for multi-tenancy support.
"""
from typing import Optional, List
from pydantic import Field
from app.models.base import BaseDocument, PyObjectId


class Tenant(BaseDocument):
    """Tenant/Institution model."""

    tenant_id: str = Field(..., description="Unique tenant identifier")
    name: str = Field(..., description="Tenant display name")
    description: Optional[str] = Field(None, description="Tenant description")
    is_active: bool = Field(default=True, description="Whether tenant is active")
    settings: dict = Field(default_factory=dict, description="Tenant-specific settings")
    allowed_models: List[str] = Field(default_factory=list, description="Allowed LLM models for this tenant")
    max_conversations_per_user: int = Field(default=100, description="Max conversations per user")
    max_messages_per_conversation: int = Field(default=500, description="Max messages per conversation")

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str},
    }


class TenantCreate(BaseDocument):
    """Schema for creating a new tenant."""

    tenant_id: str
    name: str
    description: Optional[str] = None
    settings: dict = Field(default_factory=dict)
    allowed_models: List[str] = Field(default_factory=list)
    max_conversations_per_user: int = 100
    max_messages_per_conversation: int = 500


class TenantUpdate(BaseModel):
    """Schema for updating a tenant."""

    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    settings: Optional[dict] = None
    allowed_models: Optional[List[str]] = None
    max_conversations_per_user: Optional[int] = None
    max_messages_per_conversation: Optional[int] = None

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str},
    }


from pydantic import BaseModel