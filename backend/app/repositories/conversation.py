"""
Conversation repository for conversation data access.
"""
from typing import Optional, List
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.conversation import Conversation, ConversationCreate
from app.repositories.base import BaseRepository


class ConversationRepository(BaseRepository[Conversation]):
    """Repository for conversation operations."""

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database, "conversations")

    def _document_to_model(self, doc: dict) -> Conversation:
        return Conversation(**doc)

    def _model_to_document(self, model: Conversation) -> dict:
        return model.model_dump(by_alias=True, exclude={"id"})

    async def create_conversation(self, conversation_create: ConversationCreate) -> Conversation:
        """Create a new conversation."""
        conversation = Conversation(**conversation_create.model_dump())
        return await self.create(conversation)

    async def get_by_conversation_id(self, tenant_id: str, conversation_id: str) -> Optional[Conversation]:
        """Get conversation by conversation_id within tenant."""
        return await self.get_by_field(tenant_id, "conversation_id", conversation_id)

    async def list_by_user(
        self,
        tenant_id: str,
        user_id: str,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Conversation]:
        """List conversations for a specific user."""
        return await self.list(
            tenant_id,
            skip,
            limit,
            sort=[("updated_at", -1)],
            filter_query={"user_id": user_id},
        )

    async def list_recent(
        self,
        tenant_id: str,
        limit: int = 20,
    ) -> List[Conversation]:
        """List most recent conversations across all users."""
        return await self.list(
            tenant_id,
            0,
            limit,
            sort=[("updated_at", -1)],
        )

    async def increment_message_count(
        self,
        tenant_id: str,
        conversation_id: str,
    ) -> Optional[Conversation]:
        """Increment message count by 2 (user + assistant) and update last_message_at."""
        from pymongo import ReturnDocument
        query = self._ensure_tenant({"conversation_id": conversation_id}, tenant_id)
        doc = await self.collection.find_one_and_update(
            query,
            {
                "$inc": {"message_count": 2},
                "$set": {"last_message_at": datetime.utcnow(), "updated_at": datetime.utcnow()},
            },
            return_document=ReturnDocument.AFTER,
        )
        return self._document_to_model(doc) if doc else None