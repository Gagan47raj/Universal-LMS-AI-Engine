"""
Base repository class with common CRUD operations.
"""
from typing import TypeVar, Generic, Optional, List, Dict, Any
from abc import ABC, abstractmethod
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument
from bson import ObjectId

from app.models.base import BaseDocument, PyObjectId

T = TypeVar("T", bound=BaseDocument)


class BaseRepository(Generic[T], ABC):
    """Base repository with common database operations."""

    def __init__(self, database: AsyncIOMotorDatabase, collection_name: str):
        self.database = database
        self.collection = database[collection_name]

    @abstractmethod
    def _document_to_model(self, doc: Dict[str, Any]) -> T:
        """Convert database document to model instance."""
        pass

    @abstractmethod
    def _model_to_document(self, model: T) -> Dict[str, Any]:
        """Convert model instance to database document."""
        pass

    def _ensure_tenant(self, query: Dict[str, Any], tenant_id: str) -> Dict[str, Any]:
        """Add tenant_id to query for tenant isolation."""
        query["tenant_id"] = tenant_id
        return query

    async def create(self, model: T) -> T:
        """Create a new document."""
        doc = self._model_to_document(model)
        # Remove _id if it's None to let MongoDB generate it
        if doc.get("_id") is None:
            doc.pop("_id", None)
        result = await self.collection.insert_one(doc)
        model.id = result.inserted_id
        return model

    async def get_by_id(self, tenant_id: str, doc_id: str) -> Optional[T]:
        """Get document by ID with tenant scoping."""
        query = self._ensure_tenant({"_id": ObjectId(doc_id)}, tenant_id)
        doc = await self.collection.find_one(query)
        return self._document_to_model(doc) if doc else None

    async def get_by_field(self, tenant_id: str, field: str, value: Any) -> Optional[T]:
        """Get document by a specific field with tenant scoping."""
        query = self._ensure_tenant({field: value}, tenant_id)
        doc = await self.collection.find_one(query)
        return self._document_to_model(doc) if doc else None

    async def update(self, tenant_id: str, doc_id: str, updates: Dict[str, Any]) -> Optional[T]:
        """Update document by ID with tenant scoping."""
        query = self._ensure_tenant({"_id": ObjectId(doc_id)}, tenant_id)
        # Ensure updated_at is set
        from datetime import datetime
        updates["updated_at"] = datetime.utcnow()
        doc = await self.collection.find_one_and_update(
            query,
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
        return self._document_to_model(doc) if doc else None

    async def delete(self, tenant_id: str, doc_id: str) -> bool:
        """Delete document by ID with tenant scoping."""
        query = self._ensure_tenant({"_id": ObjectId(doc_id)}, tenant_id)
        result = await self.collection.delete_one(query)
        return result.deleted_count > 0

    async def list(
        self,
        tenant_id: str,
        skip: int = 0,
        limit: int = 50,
        sort: Optional[List[tuple]] = None,
        filter_query: Optional[Dict[str, Any]] = None,
    ) -> List[T]:
        """List documents with pagination and sorting."""
        query = self._ensure_tenant({}, tenant_id)
        if filter_query:
            query.update(filter_query)

        cursor = self.collection.find(query)

        if sort:
            cursor = cursor.sort(sort)

        cursor = cursor.skip(skip).limit(limit)

        docs = await cursor.to_list(length=limit)
        return [self._document_to_model(doc) for doc in docs]

    async def count(self, tenant_id: str, filter_query: Optional[Dict[str, Any]] = None) -> int:
        """Count documents with tenant scoping."""
        query = self._ensure_tenant({}, tenant_id)
        if filter_query:
            query.update(filter_query)
        return await self.collection.count_documents(query)

    async def exists(self, tenant_id: str, field: str, value: Any) -> bool:
        """Check if document exists with given field value."""
        query = self._ensure_tenant({field: value}, tenant_id)
        doc = await self.collection.find_one(query, {"_id": 1})
        return doc is not None