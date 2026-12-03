"""
Tenant repository for tenant data access.
"""
from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.tenant import Tenant, TenantCreate
from app.repositories.base import BaseRepository


class TenantRepository(BaseRepository[Tenant]):
    """Repository for tenant operations."""

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database, "tenants")

    def _document_to_model(self, doc: dict) -> Tenant:
        return Tenant(**doc)

    def _model_to_document(self, model: Tenant) -> dict:
        return model.model_dump(by_alias=True, exclude={"id"})

    async def create_tenant(self, tenant_create: TenantCreate) -> Tenant:
        """Create a new tenant."""
        tenant = Tenant(**tenant_create.model_dump())
        return await self.create(tenant)

    async def get_by_tenant_id(self, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by tenant_id (no tenant scoping needed for platform-level)."""
        doc = await self.collection.find_one({"tenant_id": tenant_id})
        return self._document_to_model(doc) if doc else None

    async def list_active(self, skip: int = 0, limit: int = 50) -> List[Tenant]:
        """List active tenants."""
        cursor = self.collection.find({"is_active": True}).skip(skip).limit(limit)
        docs = await cursor.to_list(length=limit)
        return [self._document_to_model(doc) for doc in docs]