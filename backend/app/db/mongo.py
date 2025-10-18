from pymongo import MongoClient
from pymongo.database import Database
from app.config import settings
import logging

logger = logging.getLogger(__name__)

_mongo_client = None
_mongo_db = None


def get_mongo_client() -> MongoClient:
    """Get MongoDB client singleton"""
    global _mongo_client
    if _mongo_client is None:
        try:
            _mongo_client = MongoClient(
                settings.mongo_url,
                serverSelectionTimeoutMS=5000
            )
            # Test connection
            _mongo_client.admin.command('ping')
            logger.info("Connected to MongoDB successfully")
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    return _mongo_client


def get_mongo_db() -> Database:
    """Get MongoDB database"""
    global _mongo_db
    if _mongo_db is None:
        client = get_mongo_client()
        _mongo_db = client[settings.MONGO_DB]
    return _mongo_db


def close_mongo_connection():
    """Close MongoDB connection"""
    global _mongo_client, _mongo_db
    if _mongo_client:
        _mongo_client.close()
        _mongo_client = None
        _mongo_db = None
        logger.info("MongoDB connection closed")
