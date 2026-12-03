"""
MongoDB database connection lifecycle management.
Provides async connection pool with proper startup/shutdown handling.
"""
import logging
from contextlib import asynccontextmanager
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

from app.core.config import settings

logger = logging.getLogger(__name__)

# Global database client and database instances
_mongo_client: Optional[AsyncIOMotorClient] = None
_database: Optional[AsyncIOMotorDatabase] = None


def get_mongo_client() -> AsyncIOMotorClient:
    """Get the global MongoDB client instance."""
    global _mongo_client
    if _mongo_client is None:
        raise RuntimeError("MongoDB client not initialized. Call init_mongodb() first.")
    return _mongo_client


def get_database() -> AsyncIOMotorDatabase:
    """Get the global database instance."""
    global _database
    if _database is None:
        raise RuntimeError("Database not initialized. Call init_mongodb() first.")
    return _database


async def init_mongodb() -> None:
    """Initialize MongoDB connection pool."""
    global _mongo_client, _database

    if _mongo_client is not None:
        logger.warning("MongoDB client already initialized")
        return

    logger.info("Initializing MongoDB connection to %s", settings.mongodb_uri)

    try:
        _mongo_client = AsyncIOMotorClient(
            settings.mongodb_uri,
            maxPoolSize=settings.mongodb_max_pool_size,
            minPoolSize=settings.mongodb_min_pool_size,
            connectTimeoutMS=settings.mongodb_connect_timeout_ms,
            serverSelectionTimeoutMS=settings.mongodb_server_selection_timeout_ms,
        )

        _database = _mongo_client[settings.mongodb_database]

        # Test connection
        await _mongo_client.admin.command("ping")
        logger.info("MongoDB connection established successfully")

        # Create indexes
        await create_indexes()

    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        logger.error("Failed to connect to MongoDB: %s", e)
        raise
    except Exception as e:
        logger.exception("Unexpected error during MongoDB initialization: %s", e)
        raise


async def close_mongodb() -> None:
    """Close MongoDB connection pool."""
    global _mongo_client, _database

    if _mongo_client is not None:
        logger.info("Closing MongoDB connection")
        _mongo_client.close()
        _mongo_client = None
        _database = None
        logger.info("MongoDB connection closed")


async def create_indexes() -> None:
    """Create database indexes for all collections."""
    db = get_database()

    # Tenants collection indexes
    await db.tenants.create_index("tenant_id", unique=True)
    await db.tenants.create_index("name")
    await db.tenants.create_index("is_active")

    # Users collection indexes
    await db.users.create_index([("tenant_id", 1), ("user_id", 1)], unique=True)
    await db.users.create_index("email")
    await db.users.create_index("role")

    # Conversations collection indexes
    await db.conversations.create_index([("tenant_id", 1), ("conversation_id", 1)], unique=True)
    await db.conversations.create_index([("tenant_id", 1), ("user_id", 1)])
    await db.conversations.create_index([("tenant_id", 1), ("created_at", -1)])
    await db.conversations.create_index([("tenant_id", 1), ("updated_at", -1)])

    # Messages collection indexes
    await db.messages.create_index([("tenant_id", 1), ("conversation_id", 1), ("created_at", 1)])
    await db.messages.create_index([("tenant_id", 1), ("message_id", 1)], unique=True)

    # System prompts collection indexes
    await db.system_prompts.create_index([("tenant_id", 1), ("prompt_id", 1)], unique=True)
    await db.system_prompts.create_index([("tenant_id", 1), ("is_active", 1)])
    await db.system_prompts.create_index("version")

    # Integration configs collection indexes
    await db.integration_configs.create_index([("tenant_id", 1), ("config_id", 1)], unique=True)
    await db.integration_configs.create_index([("tenant_id", 1), ("type", 1)])

    logger.info("Database indexes created successfully")


@asynccontextmanager
async def mongodb_lifespan(app):
    """FastAPI lifespan context manager for MongoDB."""
    await init_mongodb()
    try:
        yield
    finally:
        await close_mongodb()


async def health_check_mongodb() -> dict:
    """Check MongoDB health status."""
    try:
        client = get_mongo_client()
        await client.admin.command("ping")
        return {
            "status": "healthy",
            "service": "mongodb",
            "database": settings.mongodb_database,
            "error": None,
        }
    except Exception as e:
        logger.error("MongoDB health check failed: %s", e)
        return {
            "status": "unhealthy",
            "service": "mongodb",
            "database": settings.mongodb_database,
            "error": str(e),
        }