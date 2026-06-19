"""
Campaign Pydantic Schemas

Request/response validation models for campaign endpoints.
"""

from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field


class CampaignCreate(BaseModel):
    """Schema for creating a new campaign."""
    advertiser_name: str = Field(..., min_length=1, max_length=100, examples=["TechCorp Inc."])
    campaign_name: str = Field(..., min_length=1, max_length=200, examples=["Summer Electronics Sale"])
    budget: float = Field(..., ge=0, examples=[10000.00])
    ad_id: Optional[int] = Field(None, examples=[1])
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class CampaignUpdate(BaseModel):
    """Schema for updating an existing campaign."""
    campaign_name: Optional[str] = Field(None, min_length=1, max_length=200)
    budget: Optional[float] = Field(None, ge=0)
    ad_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None


class CampaignResponse(BaseModel):
    """Schema for campaign response data."""
    id: int
    advertiser_name: str
    campaign_name: str
    budget: float
    spent: float
    ad_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: bool
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CampaignListResponse(BaseModel):
    """Schema for paginated campaign list response."""
    total: int
    campaigns: List[CampaignResponse]
