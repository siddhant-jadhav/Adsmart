"""
User Pydantic Schemas

Request/response validation models for user endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    name: str = Field(..., min_length=1, max_length=100, examples=["John Doe"])
    email: str = Field(..., max_length=150, examples=["john@example.com"])
    password: str = Field(..., min_length=6, max_length=100, examples=["securepassword123"])
    age: Optional[int] = Field(None, ge=13, le=120, examples=[28])
    gender: Optional[str] = Field(None, max_length=20, examples=["male"])
    location: Optional[str] = Field(None, max_length=100, examples=["New York, US"])
    interests: Optional[str] = Field(None, examples=["technology,sports,music"])
    role: str = Field(default="user", examples=["user"])


class UserUpdate(BaseModel):
    """Schema for updating an existing user."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=13, le=120)
    gender: Optional[str] = Field(None, max_length=20)
    location: Optional[str] = Field(None, max_length=100)
    interests: Optional[str] = None


class UserResponse(BaseModel):
    """Schema for user response data."""
    id: int
    name: str
    email: str
    age: Optional[int] = None
    gender: Optional[str] = None
    location: Optional[str] = None
    interests: Optional[str] = None
    role: str
    is_active: bool
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    """Schema for paginated user list response."""
    total: int
    users: List[UserResponse]
