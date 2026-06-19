"""
User Management Router

CRUD endpoints for user management with role-based access control.
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse
from app.services.user_service import UserService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/",
    response_model=UserListResponse,
    summary="List all users",
    description="Retrieve a paginated list of all users. Admin access required.",
)
async def list_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=500, description="Maximum records to return"),
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin"])),
) -> UserListResponse:
    """List all users with pagination."""
    users, total = UserService.list_users(db, skip=skip, limit=limit)
    return UserListResponse(
        total=total,
        users=[UserResponse.model_validate(u) for u in users],
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve a specific user's profile by their ID.",
)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> UserResponse:
    """Get a user by ID."""
    user = UserService.get_user(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found",
        )
    return UserResponse.model_validate(user)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update a user's profile information.",
)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> UserResponse:
    """Update a user's profile."""
    user = UserService.update_user(db, user_id, user_data)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found",
        )
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Delete a user account. Admin access required.",
)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin"])),
) -> None:
    """Delete a user by ID."""
    deleted = UserService.delete_user(db, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found",
        )
