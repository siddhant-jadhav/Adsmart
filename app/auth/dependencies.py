"""
Authentication Dependencies

FastAPI dependency injection for JWT authentication and role-based access control.
Supports DEV_MODE bypass for easier development/testing.
"""

import logging
from typing import List, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.auth.jwt_handler import verify_token
from app.models.user import User

logger = logging.getLogger(__name__)

# Bearer token security scheme
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """
    Extract and validate the current user from the Bearer token.

    In DEV_MODE, returns None if no token is provided (allows unauthenticated access).
    In production mode, raises 401 if token is missing or invalid.

    Args:
        credentials: Bearer token from Authorization header.
        db: Database session.

    Returns:
        User object if authenticated, None in DEV_MODE without token.

    Raises:
        HTTPException: 401 if token is invalid or user not found.
    """
    # DEV_MODE: allow unauthenticated access
    if settings.DEV_MODE and credentials is None:
        logger.debug("DEV_MODE: Allowing unauthenticated access")
        return None

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify the token
    payload = verify_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user email from token subject
    email: str = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    # Fetch user from database
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated",
        )

    return user


def require_role(allowed_roles: List[str]):
    """
    Factory for role-based access control dependency.

    Creates a FastAPI dependency that checks if the current user
    has one of the allowed roles.

    Args:
        allowed_roles: List of role names that are permitted (e.g., ["admin", "advertiser"]).

    Returns:
        Dependency function that validates user role.

    Example:
        @router.post("/ads/", dependencies=[Depends(require_role(["admin", "advertiser"]))])
    """

    async def role_checker(
        current_user: Optional[User] = Depends(get_current_user),
    ) -> Optional[User]:
        # DEV_MODE: skip role check if no user
        if settings.DEV_MODE and current_user is None:
            logger.debug("DEV_MODE: Skipping role check")
            return None

        if current_user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
            )

        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(allowed_roles)}",
            )

        return current_user

    return role_checker


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """
    Optionally extract the current user. Does not raise on missing/invalid tokens.
    Useful for endpoints that work for both authenticated and anonymous users.
    """
    if credentials is None:
        return None

    payload = verify_token(credentials.credentials)
    if payload is None:
        return None

    email = payload.get("sub")
    if email is None:
        return None

    return db.query(User).filter(User.email == email).first()
