"""
MongoDB Sync Layer

Mirrors all SQLite writes to MongoDB collections for dual-database support.
All operations are fail-safe — if MongoDB is unavailable, SQLite continues
to work normally and a warning is logged.

Collections:
    - users
    - advertisements
    - campaigns
    - impressions
    - clicks
"""

import logging
from datetime import datetime, date
from typing import Any, Dict, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)

_client = None
_db = None
_available = None  # None = not checked yet, True/False = checked


def _get_db():
    """
    Lazy-connect to MongoDB. Returns db instance or None if unavailable.
    Caches the connection so we only attempt once.
    """
    global _client, _db, _available

    if _available is False:
        return None
    if _db is not None:
        return _db

    try:
        from pymongo import MongoClient

        _client = MongoClient(settings.MONGODB_URL, serverSelectionTimeoutMS=3000)
        _client.server_info()  # Force connection test
        _db = _client[settings.MONGODB_DB_NAME]
        _available = True
        logger.info(f"MongoDB sync connected: {settings.MONGODB_DB_NAME}")
        return _db
    except Exception as e:
        _available = False
        logger.warning(f"MongoDB sync unavailable (SQLite still works fine): {e}")
        return None


def is_connected() -> bool:
    """Check if MongoDB sync is active."""
    return _get_db() is not None


def _serialize(obj: Any) -> Any:
    """Convert Python objects to MongoDB-safe types."""
    if isinstance(obj, datetime):
        return obj
    if isinstance(obj, date):
        return datetime.combine(obj, datetime.min.time())
    return obj


def _model_to_dict(model, exclude: set = None) -> Dict:
    """Convert a SQLAlchemy model instance to a plain dict."""
    exclude = exclude or set()
    data = {}
    for col in model.__table__.columns:
        if col.name not in exclude:
            val = getattr(model, col.name)
            data[col.name] = _serialize(val)
    return data


def _user_doc(user) -> Dict:
    """Build a MongoDB document from a User model, with interests as an array."""
    doc = _model_to_dict(user, exclude={"hashed_password"})
    # Store interests as a native array for better MongoDB queries
    raw = getattr(user, "interests", "") or ""
    doc["interests_list"] = [i.strip().lower() for i in raw.split(",") if i.strip()]
    return doc


# ── Sync Functions ───────────────────────────────────────────────────────────


def sync_user(user) -> None:
    """Upsert a user record to MongoDB."""
    try:
        db = _get_db()
        if db is None:
            return
        doc = _user_doc(user)
        db.users.update_one({"id": user.id}, {"$set": doc}, upsert=True)
    except Exception as e:
        logger.warning(f"MongoDB sync_user failed: {e}")


def sync_advertisement(ad) -> None:
    """Upsert an advertisement record to MongoDB."""
    try:
        db = _get_db()
        if db is None:
            return
        doc = _model_to_dict(ad)
        # Also store target interests as an array
        raw = getattr(ad, "target_interest", "") or ""
        doc["target_interests_list"] = [i.strip().lower() for i in raw.split(",") if i.strip()]
        db.advertisements.update_one({"id": ad.id}, {"$set": doc}, upsert=True)
    except Exception as e:
        logger.warning(f"MongoDB sync_advertisement failed: {e}")


def sync_campaign(campaign) -> None:
    """Upsert a campaign record to MongoDB."""
    try:
        db = _get_db()
        if db is None:
            return
        doc = _model_to_dict(campaign)
        db.campaigns.update_one({"id": campaign.id}, {"$set": doc}, upsert=True)
    except Exception as e:
        logger.warning(f"MongoDB sync_campaign failed: {e}")


def sync_impression(impression) -> None:
    """Upsert an impression record to MongoDB."""
    try:
        db = _get_db()
        if db is None:
            return
        doc = _model_to_dict(impression)
        db.impressions.update_one({"id": impression.id}, {"$set": doc}, upsert=True)
    except Exception as e:
        logger.warning(f"MongoDB sync_impression failed: {e}")


def sync_click(click) -> None:
    """Upsert a click record to MongoDB."""
    try:
        db = _get_db()
        if db is None:
            return
        doc = _model_to_dict(click)
        db.clicks.update_one({"id": click.id}, {"$set": doc}, upsert=True)
    except Exception as e:
        logger.warning(f"MongoDB sync_click failed: {e}")


# ── Delete Functions ─────────────────────────────────────────────────────────


def delete_user(user_id: int) -> None:
    """Remove a user from MongoDB."""
    try:
        db = _get_db()
        if db is None:
            return
        db.users.delete_one({"id": user_id})
    except Exception as e:
        logger.warning(f"MongoDB delete_user failed: {e}")


def delete_advertisement(ad_id: int) -> None:
    """Remove an advertisement from MongoDB."""
    try:
        db = _get_db()
        if db is None:
            return
        db.advertisements.delete_one({"id": ad_id})
    except Exception as e:
        logger.warning(f"MongoDB delete_advertisement failed: {e}")


# ── Bulk Seed ────────────────────────────────────────────────────────────────


def seed_all(users, ads, campaigns, impressions, clicks) -> bool:
    """
    Bulk-sync all seed data to MongoDB. Clears existing data first.
    Returns True if successful, False otherwise.
    """
    try:
        db = _get_db()
        if db is None:
            return False

        # Clear existing data
        db.users.delete_many({})
        db.advertisements.delete_many({})
        db.campaigns.delete_many({})
        db.impressions.delete_many({})
        db.clicks.delete_many({})

        # Insert users
        if users:
            user_docs = [_user_doc(u) for u in users]
            db.users.insert_many(user_docs)

        # Insert advertisements
        if ads:
            ad_docs = []
            for a in ads:
                doc = _model_to_dict(a)
                raw = getattr(a, "target_interest", "") or ""
                doc["target_interests_list"] = [i.strip().lower() for i in raw.split(",") if i.strip()]
                ad_docs.append(doc)
            db.advertisements.insert_many(ad_docs)

        # Insert campaigns
        if campaigns:
            camp_docs = [_model_to_dict(c) for c in campaigns]
            db.campaigns.insert_many(camp_docs)

        # Insert impressions
        if impressions:
            imp_docs = [_model_to_dict(i) for i in impressions]
            db.impressions.insert_many(imp_docs)

        # Insert clicks
        if clicks:
            click_docs = [_model_to_dict(c) for c in clicks]
            db.clicks.insert_many(click_docs)

        logger.info(
            f"MongoDB seeded: {len(users)} users, {len(ads)} ads, "
            f"{len(campaigns)} campaigns, {len(impressions)} impressions, "
            f"{len(clicks)} clicks"
        )
        return True
    except Exception as e:
        logger.warning(f"MongoDB seed_all failed (SQLite data is fine): {e}")
        return False
