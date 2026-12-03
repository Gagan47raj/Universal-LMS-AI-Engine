"""
Message repository for message data access.
"""
from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.message import Message, MessageCreate
from app.repositories.base import BaseRepository


class MessageRepository(BaseRepository[Message]):
    """Repository for message operations."""

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database, "messages")

    def _document_to_model(self, doc: dict) -> Message:
        return Message(**doc)

    def _model_to_document(self, model: Message) -> dict:
        return model.model_dump(by_alias=True, exclude={"id"})

    async def create_message(self, message_create: MessageCreate) -> Message:
        """Create a new message."""
        message = Message(**message_create.model_dump())
        return await self.create(message)

    async def get_by_message_id(self, tenant_id: str, message_id: str) -> Optional[Message]:
        """Get message by message_id within tenant."""
        return await self.get_by_field(tenant_id, "message_id", message_id)

    async def list_by_conversation(
        self,
        tenant_id: str,
        conversation_id: str,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Message]:
        """List messages for a specific conversation in chronological order."""
        return await self.list(
            tenant_id,
            skip,
            limit,
            sort=[("created_at", 1)],
            filter_query={"conversation_id": conversation_id},
        )

    async def get_conversation_messages(
        self,
        tenant_id: str,
        conversation_id: str,
        limit: int = 50,
    ) -> List[Message]:
        """Get recent messages for a conversation (for context)."""
        return await self.list(
            tenant_id,
            0,
            limit,
            sort=[("created_at", -1)],
            filter_query={"conversation_id": conversation_id},
        )

    async def count_by_conversation(self, tenant_id: str, conversation_id: str) -> int:
        """Count messages in a conversation."""
        return await self.count(tenant_id, {"conversation_id": conversation_id})

    async def delete_by_conversation(self, tenant_id: str, conversation_id: str) -> int:
        """Delete all messages for a conversation."""
        query = self._ensure_tenant({"conversation_id": conversation_id}, tenant_id)
        result = await self.collection.delete_many(query)
        return result.deleted_count