"""
Analytics Router

Endpoints for tracking impressions/clicks and generating analytics reports.
"""

import logging
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.dependencies import get_current_user, require_role
from app.models.user import User
from app.schemas.analytics import (
    ImpressionCreate,
    ClickCreate,
    ImpressionResponse,
    ClickResponse,
    AnalyticsReport,
    AdPerformance,
    FraudReport,
)
from app.services.analytics_service import AnalyticsService
from app.utils.fraud_detection import FraudDetector

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.post(
    "/impression",
    response_model=ImpressionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record an impression",
    description="Record that an ad was displayed to a user.",
)
async def record_impression(
    data: ImpressionCreate,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> ImpressionResponse:
    """Record a new ad impression."""
    impression = AnalyticsService.record_impression(db, data)
    return ImpressionResponse.model_validate(impression)


@router.post(
    "/click",
    response_model=ClickResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record a click",
    description="Record that a user clicked on an ad. Includes fraud detection.",
)
async def record_click(
    data: ClickCreate,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> ClickResponse:
    """
    Record a new ad click.

    Runs fraud detection before recording. If the click is flagged
    as fraudulent, it is still recorded but a warning is logged.
    """
    # Run fraud detection
    detector = FraudDetector(db)
    fraud_report = detector.check_click_fraud(data.user_id, data.ad_id)

    if fraud_report.is_fraudulent:
        logger.warning(
            f"FRAUD DETECTED: user={data.user_id}, ad={data.ad_id}, "
            f"reason={fraud_report.reason}, confidence={fraud_report.confidence_score}"
        )

    # Record the click regardless (for analysis purposes)
    click = AnalyticsService.record_click(db, data)
    return ClickResponse.model_validate(click)


@router.get(
    "/report",
    response_model=AnalyticsReport,
    summary="Get analytics report",
    description="Generate a comprehensive platform analytics report. Admin access required.",
)
async def get_analytics_report(
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin"])),
) -> AnalyticsReport:
    """Generate full analytics report."""
    report = AnalyticsService.get_analytics_report(db)
    return report


@router.get(
    "/top-ads",
    response_model=List[AdPerformance],
    summary="Get top performing ads",
    description="Get the top performing advertisements ranked by CTR.",
)
async def get_top_ads(
    limit: int = Query(10, ge=1, le=50, description="Number of top ads to return"),
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin"])),
) -> List[AdPerformance]:
    """Get top performing ads by CTR."""
    return AnalyticsService.get_top_performing_ads(db, limit=limit)


@router.get(
    "/ctr/{ad_id}",
    summary="Get CTR for an ad",
    description="Get the Click-Through Rate for a specific advertisement.",
)
async def get_ad_ctr(
    ad_id: int,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> dict:
    """Get CTR for a specific ad."""
    ctr = AnalyticsService.get_ad_ctr(db, ad_id)
    impressions = AnalyticsService.get_ad_impression_count(db, ad_id)
    clicks = AnalyticsService.get_ad_click_count(db, ad_id)

    return {
        "ad_id": ad_id,
        "impressions": impressions,
        "clicks": clicks,
        "ctr_percentage": ctr,
    }


@router.post(
    "/fraud-check",
    response_model=FraudReport,
    summary="Run fraud detection",
    description="Check if a click event is potentially fraudulent.",
)
async def check_fraud(
    data: ClickCreate,
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(require_role(["admin"])),
) -> FraudReport:
    """Run fraud detection on a click event."""
    detector = FraudDetector(db)
    report = detector.check_click_fraud(data.user_id, data.ad_id)
    return report
