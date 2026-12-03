"""
System Prompt repository for prompt data access.
"""
from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.system_prompt import SystemPrompt, SystemPromptCreate
from app.repositories.base import BaseRepository


class SystemPromptRepository(BaseRepository[SystemPrompt]):
    """Repository for system prompt operations."""

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database, "system_prompts")

    def _document_to_model(self, doc: dict) -> SystemPrompt:
        return SystemPrompt(**doc)

    def _model_to_document(self, model: SystemPrompt) -> dict:
        return model.model_dump(by_alias=True, exclude={"id"})

    async def create_prompt(self, prompt_create: SystemPromptCreate) -> SystemPrompt:
        """Create a new system prompt."""
        prompt = SystemPrompt(**prompt_create.model_dump())
        return await self.create(prompt)

    async def get_by_prompt_id(self, tenant_id: str, prompt_id: str) -> Optional[SystemPrompt]:
        """Get prompt by prompt_id within tenant."""
        return await self.get_by_field(tenant_id, "prompt_id", prompt_id)

    async def get_active_default(self, tenant_id: str) -> Optional[SystemPrompt]:
        """Get the active default prompt for a tenant."""
        query = self._ensure_tenant({"is_active": True, "is_default": True}, tenant_id)
        doc = await self.collection.find_one(query)
        return self._document_to_model(doc) if doc else None

    async def list_active(self, tenant_id: str, skip: int = 0, limit: int = 50) -> List[SystemPrompt]:
        """List active prompts for a tenant."""
        return await self.list(
            tenant_id,
            skip,
            limit,
            sort=[("version", -1)],
            filter_query={"is_active": True},
        )

    async def set_default(self, tenant_id: str, prompt_id: str) -> bool:
        """Set a prompt as default (unsets others)."""
        # First, unset all defaults
        query = self._ensure_tenant({"is_default": True}, tenant_id)
        await self.collection.update_many(query, {"$set": {"is_default": False, "updated_at": __import__("datetime").datetime.utcnow()}})

        # Then set the new default
        query = self._ensure_tenant({"prompt_id": prompt_id}, tenant_id)
        result = await self.collection.update_one(
            query,
            {"$set": {"is_default": True, "updated_at": __import__("datetime").datetime.utcnow()}},
        )
        return result.modified_count > 0