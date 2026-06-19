"""
Database Configuration Module

Provides SQLAlchemy engine, session factory, and base model.
Supports SQLite (default) and MongoDB (optional via motor).
"""

import logging
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

logger = logging.getLogger(__name__)

# ── SQLAlchemy Setup ─────────────────────────────────────────────────────────

# SQLite requires check_same_thread=False for FastAPI's async nature
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=settings.DEBUG,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db() -> Generator:
    """
    Dependency that provides a database session per request.
    Ensures the session is closed after the request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Create all database tables.
    Called on application startup.
    """
    # Import all models so they are registered with Base.metadata
    from app.models import user, advertisement, campaign, impression, click  # noqa: F401

    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")


# ── MongoDB Setup (Optional) ────────────────────────────────────────────────

_mongo_client = None
_mongo_db = None


def get_mongo_db():
    """
    Returns the MongoDB database instance.
    Only available when DB_BACKEND=mongodb.
    """
    global _mongo_client, _mongo_db

    if settings.DB_BACKEND != "mongodb":
        raise RuntimeError("MongoDB is not configured. Set DB_BACKEND=mongodb in .env")

    if _mongo_client is None:
        try:
            from pymongo import MongoClient
            _mongo_client = MongoClient(settings.MONGODB_URL)
            _mongo_db = _mongo_client[settings.MONGODB_DB_NAME]
            logger.info(f"Connected to MongoDB: {settings.MONGODB_DB_NAME}")
        except ImportError:
            raise RuntimeError("pymongo is not installed. Run: pip install pymongo")

    return _mongo_db
