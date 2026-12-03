"""
Integration Config repository for integration data access.
"""
from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.integration_config import IntegrationConfig, IntegrationConfigCreate
from app.repositories.base import BaseRepository


class IntegrationConfigRepository(BaseRepository[IntegrationConfig]):
    """Repository for integration config operations."""

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database, "integration_configs")

    def _document_to_model(self, doc: dict) -> IntegrationConfig:
        return IntegrationConfig(**doc)

    def _model_to_document(self, model: IntegrationConfig) -> dict:
        return model.model_dump(by_alias=True, exclude={"id"})

    async def create_config(self, config_create: IntegrationConfigCreate) -> IntegrationConfig:
        """Create a new integration config."""
        config = IntegrationConfig(**config_create.model_dump())
        return await self.create(config)

    async def get_by_config_id(self, tenant_id: str, config_id: str) -> Optional[IntegrationConfig]:
        """Get config by config_id within tenant."""
        return await self.get_by_field(tenant_id, "config_id", config_id)

    async def list_by_type(self, tenant_id: str, type: str, skip: int = 0, limit: int = 50) -> List[IntegrationConfig]:
        """List configs by type within tenant."""
        return await self.list(
            tenant_id,
            skip,
            limit,
            filter_query={"type": type},
        )

    async def list_active(self, tenant_id: str, skip: int = 0, limit: int = 50) -> List[IntegrationConfig]:
        """List active configs for a tenant."""
        return await self.list(
            tenant_id,
            skip,
            limit,
            filter_query={"is_active": True},
        )