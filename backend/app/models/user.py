"""
User model for authentication and authorization.
"""
from typing import Optional, List
from datetime import datetime
from pydantic import Field, EmailStr
from app.models.base import BaseDocument, PyObjectId


class UserRole(str):
    """User role constants."""
    PLATFORM_ADMIN = "platform_admin"
    TENANT_ADMIN = "tenant_admin"
    INSTRUCTOR = "instructor"
    STUDENT = "student"
    INTEGRATION_SERVICE = "integration_service"


class User(BaseDocument):
    """User model."""

    user_id: str = Field(..., description="Unique user identifier within tenant")
    email: EmailStr = Field(..., description="User email address")
    full_name: str = Field(..., description="User full name")
    role: str = Field(..., description="User role")
    is_active: bool = Field(default=True, description="Whether user is active")
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")
    preferences: dict = Field(default_factory=dict, description="User preferences")
    metadata: dict = Field(default_factory=dict, description="Additional metadata")

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str},
    }


class UserCreate(BaseDocument):
    """Schema for creating a new user."""

    user_id: str
    email: EmailStr
    full_name: str
    role: str
    is_active: bool = True
    preferences: dict = Field(default_factory=dict)
    metadata: dict = Field(default_factory=dict)


class UserUpdate(BaseModel):
    """Schema for updating a user."""

    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    preferences: Optional[dict] = None
    metadata: Optional[dict] = None

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {PyObjectId: str},
    }