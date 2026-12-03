"""
User repository for user data access.
"""
from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.user import User, UserCreate
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for user operations."""

    def __init__(self, database: AsyncIOMotorDatabase):
        super().__init__(database, "users")

    def _document_to_model(self, doc: dict) -> User:
        return User(**doc)

    def _model_to_document(self, model: User) -> dict:
        return model.model_dump(by_alias=True, exclude={"id"})

    async def create_user(self, user_create: UserCreate) -> User:
        """Create a new user."""
        user = User(**user_create.model_dump())
        return await self.create(user)

    async def get_by_user_id(self, tenant_id: str, user_id: str) -> Optional[User]:
        """Get user by user_id within tenant."""
        return await self.get_by_field(tenant_id, "user_id", user_id)

    async def get_by_email(self, tenant_id: str, email: str) -> Optional[User]:
        """Get user by email within tenant."""
        return await self.get_by_field(tenant_id, "email", email)

    async def list_by_role(self, tenant_id: str, role: str, skip: int = 0, limit: int = 50) -> List[User]:
        """List users by role within tenant."""
        return await self.list(tenant_id, skip, limit, filter_query={"role": role})

    async def list_active(self, tenant_id: str, skip: int = 0, limit: int = 50) -> List[User]:
        """List active users within tenant."""
        return await self.list(tenant_id, skip, limit, filter_query={"is_active": True})