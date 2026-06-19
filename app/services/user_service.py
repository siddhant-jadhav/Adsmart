"""
User Management Service

Handles all user CRUD operations, password hashing, and profile management.
"""

import logging
from typing import Optional, List

from app.services import mongo_sync

import bcrypt
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate

logger = logging.getLogger(__name__)


class UserService:
    """Service layer for user management operations."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a plain text password using bcrypt."""
        password_bytes = password.encode("utf-8")
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain text password against a bcrypt hash."""
        try:
            return bcrypt.checkpw(
                plain_password.encode("utf-8"),
                hashed_password.encode("utf-8"),
            )
        except Exception:
            return False

    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """
        Create a new user with hashed password.

        Args:
            db: Database session.
            user_data: Validated user creation data.

        Returns:
            Created User object.

        Raises:
            ValueError: If email already exists.
        """
        # Check for duplicate email
        existing = db.query(User).filter(User.email == user_data.email).first()
        if existing:
            raise ValueError(f"User with email '{user_data.email}' already exists")

        user = User(
            name=user_data.name,
            email=user_data.email,
            hashed_password=UserService.hash_password(user_data.password),
            age=user_data.age,
            gender=user_data.gender,
            location=user_data.location,
            interests=user_data.interests,
            role=user_data.role,
        )

        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"Created user: {user.email} (role={user.role})")
        mongo_sync.sync_user(user)
        return user

    @staticmethod
    def get_user(db: Session, user_id: int) -> Optional[User]:
        """Fetch a user by ID."""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Fetch a user by email address."""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def list_users(
        db: Session,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[List[User], int]:
        """
        List users with pagination.

        Returns:
            Tuple of (users list, total count).
        """
        total = db.query(User).count()
        users = db.query(User).offset(skip).limit(limit).all()
        return users, total

    @staticmethod
    def update_user(
        db: Session,
        user_id: int,
        user_data: UserUpdate,
    ) -> Optional[User]:
        """
        Update an existing user's profile.

        Args:
            db: Database session.
            user_id: ID of user to update.
            user_data: Fields to update (only non-None fields are applied).

        Returns:
            Updated User object, or None if not found.
        """
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            return None

        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)

        db.commit()
        db.refresh(user)
        logger.info(f"Updated user: {user.email}")
        mongo_sync.sync_user(user)
        return user

    @staticmethod
    def delete_user(db: Session, user_id: int) -> bool:
        """
        Delete a user by ID.

        Returns:
            True if deleted, False if not found.
        """
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            return False

        db.delete(user)
        db.commit()
        logger.info(f"Deleted user ID: {user_id}")
        mongo_sync.delete_user(user_id)
        return True

    @staticmethod
    def authenticate_user(
        db: Session,
        email: str,
        password: str,
    ) -> Optional[User]:
        """
        Authenticate a user with email and password.

        Returns:
            User object if credentials are valid, None otherwise.
        """
        user = UserService.get_user_by_email(db, email)
        if user is None:
            return None
        if not UserService.verify_password(password, user.hashed_password):
            return None
        return user
