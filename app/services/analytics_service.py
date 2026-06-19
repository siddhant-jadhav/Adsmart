"""
Analytics Service

Tracks impressions, clicks, calculates CTR, and generates analytics reports.
Uses Pandas for data aggregation and reporting.
"""

import logging
from datetime import datetime

from app.services import mongo_sync
from typing import List, Optional

import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.impression import Impression
from app.models.click import Click
from app.models.advertisement import Advertisement
from app.models.campaign import Campaign
from app.models.user import User
from app.schemas.analytics import (
    AdPerformance,
    AnalyticsReport,
    ImpressionCreate,
    ClickCreate,
)

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service layer for analytics, tracking, and reporting operations."""

    # ── Event Tracking ───────────────────────────────────────────────────

    @staticmethod
    def record_impression(db: Session, data: ImpressionCreate) -> Impression:
        """
        Record a new ad impression event.

        Args:
            db: Database session.
            data: Impression data with user_id and ad_id.

        Returns:
            Created Impression object.
        """
        impression = Impression(
            user_id=data.user_id,
            ad_id=data.ad_id,
            timestamp=datetime.utcnow(),
        )
        db.add(impression)
        db.commit()
        db.refresh(impression)
        logger.debug(f"Recorded impression: user={data.user_id}, ad={data.ad_id}")
        mongo_sync.sync_impression(impression)
        return impression

    @staticmethod
    def record_click(db: Session, data: ClickCreate) -> Click:
        """
        Record a new ad click event.

        Args:
            db: Database session.
            data: Click data with user_id and ad_id.

        Returns:
            Created Click object.
        """
        click = Click(
            user_id=data.user_id,
            ad_id=data.ad_id,
            timestamp=datetime.utcnow(),
        )
        db.add(click)
        db.commit()
        db.refresh(click)
        logger.debug(f"Recorded click: user={data.user_id}, ad={data.ad_id}")
        mongo_sync.sync_click(click)
        return click

    # ── CTR Calculations ─────────────────────────────────────────────────

    @staticmethod
    def get_ad_ctr(db: Session, ad_id: int) -> float:
        """
        Calculate the Click-Through Rate for a specific ad.

        CTR = (clicks / impressions) * 100

        Returns:
            CTR as a percentage (0.0 if no impressions).
        """
        impressions = db.query(func.count(Impression.id)).filter(
            Impression.ad_id == ad_id
        ).scalar() or 0

        clicks = db.query(func.count(Click.id)).filter(
            Click.ad_id == ad_id
        ).scalar() or 0

        if impressions == 0:
            return 0.0

        return round((clicks / impressions) * 100, 2)

    @staticmethod
    def get_ad_impression_count(db: Session, ad_id: int) -> int:
        """Get total impression count for an ad."""
        return db.query(func.count(Impression.id)).filter(
            Impression.ad_id == ad_id
        ).scalar() or 0

    @staticmethod
    def get_ad_click_count(db: Session, ad_id: int) -> int:
        """Get total click count for an ad."""
        return db.query(func.count(Click.id)).filter(
            Click.ad_id == ad_id
        ).scalar() or 0

    # ── Reporting ────────────────────────────────────────────────────────

    @staticmethod
    def get_top_performing_ads(
        db: Session,
        limit: int = 10,
    ) -> List[AdPerformance]:
        """
        Get top performing advertisements ranked by CTR.

        Uses Pandas for efficient aggregation across impressions and clicks.

        Args:
            db: Database session.
            limit: Maximum number of ads to return.

        Returns:
            List of AdPerformance objects sorted by CTR descending.
        """
        # Fetch all ads
        ads = db.query(Advertisement).all()
        if not ads:
            return []

        # Build performance data using Pandas
        performance_data = []
        for ad in ads:
            imp_count = db.query(func.count(Impression.id)).filter(
                Impression.ad_id == ad.id
            ).scalar() or 0

            click_count = db.query(func.count(Click.id)).filter(
                Click.ad_id == ad.id
            ).scalar() or 0

            ctr = round((click_count / imp_count) * 100, 2) if imp_count > 0 else 0.0

            performance_data.append({
                "ad_id": ad.id,
                "ad_title": ad.title,
                "category": ad.category,
                "impressions": imp_count,
                "clicks": click_count,
                "ctr": ctr,
                "budget": ad.budget,
                "spent": click_count * ad.cost_per_click,
            })

        # Use Pandas to sort and limit
        df = pd.DataFrame(performance_data)
        df = df.sort_values("ctr", ascending=False).head(limit)

        return [
            AdPerformance(**row)
            for _, row in df.iterrows()
        ]

    @staticmethod
    def get_analytics_report(db: Session) -> AnalyticsReport:
        """
        Generate a comprehensive analytics report for the entire platform.

        Aggregates totals for users, ads, campaigns, impressions, clicks,
        and calculates the overall CTR.

        Returns:
            AnalyticsReport with all platform metrics.
        """
        total_users = db.query(func.count(User.id)).scalar() or 0
        total_ads = db.query(func.count(Advertisement.id)).scalar() or 0
        total_campaigns = db.query(func.count(Campaign.id)).scalar() or 0
        total_impressions = db.query(func.count(Impression.id)).scalar() or 0
        total_clicks = db.query(func.count(Click.id)).scalar() or 0

        overall_ctr = 0.0
        if total_impressions > 0:
            overall_ctr = round((total_clicks / total_impressions) * 100, 2)

        top_ads = AnalyticsService.get_top_performing_ads(db, limit=10)

        return AnalyticsReport(
            total_users=total_users,
            total_ads=total_ads,
            total_campaigns=total_campaigns,
            total_impressions=total_impressions,
            total_clicks=total_clicks,
            overall_ctr=overall_ctr,
            top_performing_ads=top_ads,
            report_generated_at=datetime.utcnow(),
        )

    @staticmethod
    def get_impressions_over_time(db: Session) -> pd.DataFrame:
        """
        Get impression counts grouped by date.

        Returns:
            Pandas DataFrame with columns ['date', 'count'].
        """
        impressions = db.query(Impression).all()
        if not impressions:
            return pd.DataFrame(columns=["date", "count"])

        data = [{"timestamp": imp.timestamp} for imp in impressions]
        df = pd.DataFrame(data)
        df["date"] = pd.to_datetime(df["timestamp"]).dt.date
        result = df.groupby("date").size().reset_index(name="count")
        return result

    @staticmethod
    def get_category_distribution(db: Session) -> pd.DataFrame:
        """
        Get advertisement count by category.

        Returns:
            Pandas DataFrame with columns ['category', 'count'].
        """
        ads = db.query(Advertisement).all()
        if not ads:
            return pd.DataFrame(columns=["category", "count"])

        data = [{"category": ad.category} for ad in ads]
        df = pd.DataFrame(data)
        result = df.groupby("category").size().reset_index(name="count")
        return result
