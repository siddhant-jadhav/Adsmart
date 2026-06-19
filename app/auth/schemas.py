"""
Authentication Schemas

Pydantic models for login/register request and token response.
"""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Schema for user login."""
    email: str = Field(..., examples=["john@example.com"])
    password: str = Field(..., examples=["securepassword123"])


class RegisterRequest(BaseModel):
    """Schema for user registration."""
    name: str = Field(..., min_length=1, max_length=100, examples=["John Doe"])
    email: str = Field(..., max_length=150, examples=["john@example.com"])
    password: str = Field(..., min_length=6, max_length=100, examples=["securepassword123"])
    age: int | None = Field(None, ge=13, le=120, examples=[28])
    gender: str | None = Field(None, max_length=20, examples=["male"])
    location: str | None = Field(None, max_length=100, examples=["New York, US"])
    interests: str | None = Field(None, examples=["technology,sports,music"])
    role: str = Field(default="user", examples=["user"])


class TokenResponse(BaseModel):
    """Schema for JWT token response."""
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str
    role: str
