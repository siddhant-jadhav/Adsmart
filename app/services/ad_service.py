"""
Advertisement & Campaign Management Service

Handles CRUD operations for advertisements and campaigns.
"""

import logging
from typing import Optional, List

from app.services import mongo_sync

from sqlalchemy.orm import Session

from app.models.advertisement import Advertisement
from app.models.campaign import Campaign
from app.schemas.advertisement import AdCreate, AdUpdate
from app.schemas.campaign import CampaignCreate, CampaignUpdate

logger = logging.getLogger(__name__)


class AdService:
    """Service layer for advertisement management operations."""

    # ── Advertisement CRUD ───────────────────────────────────────────────

    @staticmethod
    def create_ad(db: Session, ad_data: AdCreate) -> Advertisement:
        """
        Create a new advertisement.

        Args:
            db: Database session.
            ad_data: Validated advertisement data.

        Returns:
            Created Advertisement object.
        """
        ad = Advertisement(
            title=ad_data.title,
            description=ad_data.description,
            category=ad_data.category,
            target_interest=ad_data.target_interest,
            budget=ad_data.budget,
            cost_per_click=ad_data.cost_per_click,
            image_url=ad_data.image_url,
            landing_url=ad_data.landing_url,
        )

        db.add(ad)
        db.commit()
        db.refresh(ad)
        logger.info(f"Created advertisement: {ad.title} (category={ad.category})")
        mongo_sync.sync_advertisement(ad)
        return ad

    @staticmethod
    def get_ad(db: Session, ad_id: int) -> Optional[Advertisement]:
        """Fetch an advertisement by ID."""
        return db.query(Advertisement).filter(Advertisement.id == ad_id).first()

    @staticmethod
    def list_ads(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        active_only: bool = True,
    ) -> tuple[List[Advertisement], int]:
        """
        List advertisements with optional filtering and pagination.

        Args:
            db: Database session.
            skip: Number of records to skip.
            limit: Maximum records to return.
            category: Optional filter by category.
            active_only: If True, only return active ads.

        Returns:
            Tuple of (ads list, total count).
        """
        query = db.query(Advertisement)

        if active_only:
            query = query.filter(Advertisement.is_active == 1)
        if category:
            query = query.filter(Advertisement.category == category)

        total = query.count()
        ads = query.offset(skip).limit(limit).all()
        return ads, total

    @staticmethod
    def update_ad(
        db: Session,
        ad_id: int,
        ad_data: AdUpdate,
    ) -> Optional[Advertisement]:
        """
        Update an existing advertisement.

        Returns:
            Updated Advertisement, or None if not found.
        """
        ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
        if ad is None:
            return None

        update_data = ad_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(ad, field, value)

        db.commit()
        db.refresh(ad)
        logger.info(f"Updated advertisement: {ad.title}")
        mongo_sync.sync_advertisement(ad)
        return ad

    @staticmethod
    def delete_ad(db: Session, ad_id: int) -> bool:
        """Delete an advertisement by ID."""
        ad = db.query(Advertisement).filter(Advertisement.id == ad_id).first()
        if ad is None:
            return False

        db.delete(ad)
        db.commit()
        logger.info(f"Deleted advertisement ID: {ad_id}")
        mongo_sync.delete_advertisement(ad_id)
        return True

    # ── Campaign CRUD ────────────────────────────────────────────────────

    @staticmethod
    def create_campaign(db: Session, campaign_data: CampaignCreate) -> Campaign:
        """Create a new advertising campaign."""
        campaign = Campaign(
            advertiser_name=campaign_data.advertiser_name,
            campaign_name=campaign_data.campaign_name,
            budget=campaign_data.budget,
            ad_id=campaign_data.ad_id,
            start_date=campaign_data.start_date,
            end_date=campaign_data.end_date,
        )

        db.add(campaign)
        db.commit()
        db.refresh(campaign)
        logger.info(f"Created campaign: {campaign.campaign_name}")
        mongo_sync.sync_campaign(campaign)
        return campaign

    @staticmethod
    def get_campaign(db: Session, campaign_id: int) -> Optional[Campaign]:
        """Fetch a campaign by ID."""
        return db.query(Campaign).filter(Campaign.id == campaign_id).first()

    @staticmethod
    def list_campaigns(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True,
    ) -> tuple[List[Campaign], int]:
        """List campaigns with optional filtering and pagination."""
        query = db.query(Campaign)

        if active_only:
            query = query.filter(Campaign.is_active == 1)

        total = query.count()
        campaigns = query.offset(skip).limit(limit).all()
        return campaigns, total

    @staticmethod
    def update_campaign(
        db: Session,
        campaign_id: int,
        campaign_data: CampaignUpdate,
    ) -> Optional[Campaign]:
        """Update an existing campaign."""
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if campaign is None:
            return None

        update_data = campaign_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(campaign, field, value)

        db.commit()
        db.refresh(campaign)
        logger.info(f"Updated campaign: {campaign.campaign_name}")
        mongo_sync.sync_campaign(campaign)
        return campaign
