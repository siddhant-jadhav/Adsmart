"""
Advertisement & Campaign Router

CRUD endpoints for managing advertisements and campaigns.
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.advertisement import AdCreate, AdUpdate, AdResponse, AdListResponse
from app.schemas.campaign import (
    CampaignCreate,
    CampaignUpdate,
    CampaignResponse,
    CampaignListResponse,
)
from app.services.ad_service import AdService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Advertisements & Campaigns"])


# ── Advertisement Endpoints ──────────────────────────────────────────────────

@router.post(
    "/ads/",
    response_model=AdResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create advertisement",
    description="Create a new advertisement. Advertiser or Admin access required.",
)
async def create_ad(
    ad_data: AdCreate,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin", "advertiser"])),
) -> AdResponse:
    """Create a new advertisement."""
    ad = AdService.create_ad(db, ad_data)
    return AdResponse.model_validate(ad)


@router.get(
    "/ads/",
    response_model=AdListResponse,
    summary="List advertisements",
    description="Retrieve a paginated list of advertisements with optional filtering.",
)
async def list_ads(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    category: Optional[str] = Query(None, description="Filter by category"),
    active_only: bool = Query(True, description="Show only active ads"),
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> AdListResponse:
    """List advertisements with filters."""
    ads, total = AdService.list_ads(
        db, skip=skip, limit=limit, category=category, active_only=active_only
    )
    return AdListResponse(
        total=total,
        advertisements=[AdResponse.model_validate(a) for a in ads],
    )


@router.get(
    "/ads/{ad_id}",
    response_model=AdResponse,
    summary="Get advertisement",
    description="Retrieve a specific advertisement by ID.",
)
async def get_ad(
    ad_id: int,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> AdResponse:
    """Get an advertisement by ID."""
    ad = AdService.get_ad(db, ad_id)
    if ad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Advertisement with ID {ad_id} not found",
        )
    return AdResponse.model_validate(ad)


@router.put(
    "/ads/{ad_id}",
    response_model=AdResponse,
    summary="Update advertisement",
    description="Update an existing advertisement. Advertiser or Admin access required.",
)
async def update_ad(
    ad_id: int,
    ad_data: AdUpdate,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin", "advertiser"])),
) -> AdResponse:
    """Update an advertisement."""
    ad = AdService.update_ad(db, ad_id, ad_data)
    if ad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Advertisement with ID {ad_id} not found",
        )
    return AdResponse.model_validate(ad)


@router.delete(
    "/ads/{ad_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete advertisement",
    description="Delete an advertisement. Admin access required.",
)
async def delete_ad(
    ad_id: int,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin"])),
) -> None:
    """Delete an advertisement by ID."""
    deleted = AdService.delete_ad(db, ad_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Advertisement with ID {ad_id} not found",
        )


# ── Campaign Endpoints ───────────────────────────────────────────────────────

@router.post(
    "/campaigns/",
    response_model=CampaignResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create campaign",
    description="Create a new advertising campaign. Advertiser or Admin access required.",
)
async def create_campaign(
    campaign_data: CampaignCreate,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin", "advertiser"])),
) -> CampaignResponse:
    """Create a new campaign."""
    campaign = AdService.create_campaign(db, campaign_data)
    return CampaignResponse.model_validate(campaign)


@router.get(
    "/campaigns/",
    response_model=CampaignListResponse,
    summary="List campaigns",
    description="Retrieve a paginated list of campaigns.",
)
async def list_campaigns(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    active_only: bool = Query(True, description="Show only active campaigns"),
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> CampaignListResponse:
    """List campaigns."""
    campaigns, total = AdService.list_campaigns(
        db, skip=skip, limit=limit, active_only=active_only
    )
    return CampaignListResponse(
        total=total,
        campaigns=[CampaignResponse.model_validate(c) for c in campaigns],
    )


@router.get(
    "/campaigns/{campaign_id}",
    response_model=CampaignResponse,
    summary="Get campaign",
    description="Retrieve a specific campaign by ID.",
)
async def get_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> CampaignResponse:
    """Get a campaign by ID."""
    campaign = AdService.get_campaign(db, campaign_id)
    if campaign is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} not found",
        )
    return CampaignResponse.model_validate(campaign)
