"""
Base models and mixins for database documents.
"""
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field, ConfigDict
from bson import ObjectId


class PyObjectId(ObjectId):
    """Custom ObjectId type for Pydantic v2 compatibility."""

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema, handler):
        return handler(core_schema)

    @classmethod
    def __get_pydantic_core_schema__(cls, core_schema, handler):
        from pydantic_core import core_schema as cs
        return cs.with_info_plain_validator_function(cls._validate)

    @classmethod
    def _validate(cls, v: Any, _info) -> ObjectId:
        """Validate and convert to ObjectId. Pydantic v2 passes _info as second arg."""
        if isinstance(v, ObjectId):
            return v
        if isinstance(v, str) and ObjectId.is_valid(v):
            return ObjectId(v)
        raise ValueError("Invalid ObjectId")

    @classmethod
    def validate(cls, v: Any) -> ObjectId:
        """Legacy validate method for backwards compatibility."""
        return cls._validate(v, None)


class TimestampMixin(BaseModel):
    """Mixin for created_at and updated_at timestamps."""

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def update_timestamp(self) -> None:
        """Update the updated_at timestamp to now."""
        self.updated_at = datetime.utcnow()


class TenantAwareMixin(BaseModel):
    """Mixin for tenant-scoped documents."""

    tenant_id: str = Field(..., description="Tenant identifier for multi-tenancy")


class BaseDocument(TimestampMixin, TenantAwareMixin):
    """Base document model with common fields."""

    id: Optional[PyObjectId] = Field(default=None, alias="_id")

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
    )