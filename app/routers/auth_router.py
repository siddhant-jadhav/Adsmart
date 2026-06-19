"""
Authentication Router

Handles user registration and login endpoints.
Returns JWT tokens for authenticated sessions.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.jwt_handler import create_access_token
from app.auth.schemas import LoginRequest, RegisterRequest, TokenResponse
from app.services.user_service import UserService
from app.schemas.user import UserCreate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account and return a JWT access token.",
)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Register a new user and return JWT token."""
    try:
        user_data = UserCreate(
            name=request.name,
            email=request.email,
            password=request.password,
            age=request.age,
            gender=request.gender,
            location=request.location,
            interests=request.interests,
            role=request.role,
        )
        user = UserService.create_user(db, user_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    # Generate JWT token
    access_token = create_access_token(data={"sub": user.email, "role": user.role})

    logger.info(f"User registered: {user.email}")
    return TokenResponse(
        access_token=access_token,
        user_id=user.id,
        email=user.email,
        role=user.role,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login user",
    description="Authenticate with email and password, return a JWT access token.",
)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """Authenticate user and return JWT token."""
    user = UserService.authenticate_user(db, request.email, request.password)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate JWT token
    access_token = create_access_token(data={"sub": user.email, "role": user.role})

    logger.info(f"User logged in: {user.email}")
    return TokenResponse(
        access_token=access_token,
        user_id=user.id,
        email=user.email,
        role=user.role,
    )
