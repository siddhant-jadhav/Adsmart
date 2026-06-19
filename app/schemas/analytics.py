"""
Analytics Pydantic Schemas

Request/response validation models for analytics and reporting endpoints.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field


class ImpressionCreate(BaseModel):
    """Schema for recording a new impression."""
    user_id: int = Field(..., examples=[1])
    ad_id: int = Field(..., examples=[1])


class ClickCreate(BaseModel):
    """Schema for recording a new click."""
    user_id: int = Field(..., examples=[1])
    ad_id: int = Field(..., examples=[1])


class ImpressionResponse(BaseModel):
    """Schema for impression response data."""
    id: int
    user_id: int
    ad_id: int
    timestamp: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ClickResponse(BaseModel):
    """Schema for click response data."""
    id: int
    user_id: int
    ad_id: int
    timestamp: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AdPerformance(BaseModel):
    """Performance metrics for a single advertisement."""
    ad_id: int
    ad_title: str
    category: str
    impressions: int
    clicks: int
    ctr: float = Field(..., ge=0, description="Click-through rate as percentage")
    budget: float
    spent: float


class AnalyticsReport(BaseModel):
    """Comprehensive analytics report for the platform."""
    total_users: int
    total_ads: int
    total_campaigns: int
    total_impressions: int
    total_clicks: int
    overall_ctr: float = Field(..., ge=0, description="Overall CTR as percentage")
    top_performing_ads: List[AdPerformance]
    report_generated_at: datetime


class FraudReport(BaseModel):
    """Report from the fraud detection module."""
    user_id: int
    ad_id: int
    is_fraudulent: bool
    reason: Optional[str] = None
    confidence_score: float = Field(..., ge=0, le=1)
    checked_at: datetime
