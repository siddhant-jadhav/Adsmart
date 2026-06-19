"""
Advertisement Pydantic Schemas

Request/response validation models for advertisement endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field


class AdCreate(BaseModel):
    """Schema for creating a new advertisement."""
    title: str = Field(..., min_length=1, max_length=200, examples=["Premium Tech Gadgets Sale"])
    description: Optional[str] = Field(None, examples=["Get 50% off on all electronics"])
    category: str = Field(..., max_length=50, examples=["technology"])
    target_interest: str = Field(..., examples=["technology,gadgets,electronics"])
    budget: float = Field(..., ge=0, examples=[5000.00])
    cost_per_click: float = Field(default=0.10, ge=0, examples=[0.50])
    image_url: Optional[str] = Field(None, examples=["https://example.com/ad.jpg"])
    landing_url: Optional[str] = Field(None, examples=["https://example.com/promo"])


class AdUpdate(BaseModel):
    """Schema for updating an existing advertisement."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=50)
    target_interest: Optional[str] = None
    budget: Optional[float] = Field(None, ge=0)
    cost_per_click: Optional[float] = Field(None, ge=0)
    image_url: Optional[str] = None
    landing_url: Optional[str] = None
    is_active: Optional[bool] = None


class AdResponse(BaseModel):
    """Schema for advertisement response data."""
    id: int
    title: str
    description: Optional[str] = None
    category: str
    target_interest: str
    budget: float
    cost_per_click: float
    image_url: Optional[str] = None
    landing_url: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AdListResponse(BaseModel):
    """Schema for paginated advertisement list response."""
    total: int
    advertisements: List[AdResponse]


class AdRecommendation(BaseModel):
    """Schema for a recommended advertisement with score."""
    ad: AdResponse
    score: float = Field(..., ge=0, le=1)
    interest_match_score: float
    ctr_score: float
    popularity_score: float
