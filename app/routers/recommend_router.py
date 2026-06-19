"""
Ad Recommendation Router

Delivers personalized advertisement recommendations to users.
Core endpoint: GET /recommend/{user_id}
"""

import logging
from typing import Optional, List, Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.services.recommendation_engine import AdRecommendationEngine
from app.services.analytics_service import AnalyticsService
from app.schemas.analytics import ImpressionCreate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/recommend", tags=["Recommendations"])


@router.get(
    "/{user_id}",
    summary="Get personalized ad recommendation",
    description=(
        "Returns the best advertisement(s) for a specific user based on "
        "interest matching, CTR history, and ad popularity. "
        "Automatically records an impression for the recommended ad."
    ),
)
async def recommend_ad(
    user_id: int,
    top_n: int = Query(1, ge=1, le=20, description="Number of recommendations"),
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Get personalized ad recommendation for a user.

    The recommendation engine scores all active ads against the user's
    profile using the weighted formula:
        score = 0.5 * interest_match + 0.3 * ctr_score + 0.2 * popularity_score

    An impression is automatically recorded for the top recommended ad.
    """
    # Initialize and load the recommendation engine
    engine = AdRecommendationEngine(db)
    engine.load_ads()
    engine.load_users()

    # Get recommendations
    recommendations = engine.recommend_ad(user_id, top_n=top_n)

    if recommendations is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found or no ads available",
        )

    if not recommendations:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No advertisements available for recommendation",
        )

    # Record impression for the top recommended ad
    top_ad = recommendations[0]
    try:
        AnalyticsService.record_impression(
            db,
            ImpressionCreate(user_id=user_id, ad_id=top_ad["ad_id"]),
        )
    except Exception as e:
        logger.warning(f"Failed to record impression: {e}")

    return {
        "user_id": user_id,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations,
    }


@router.get(
    "/batch/{segment_name}",
    summary="Get recommendations for a user segment",
    description="Returns ad recommendations for all users in a named segment.",
)
async def recommend_for_segment(
    segment_name: str,
    top_n: int = Query(3, ge=1, le=10),
    db: Session = Depends(get_db),
    _current_user: Optional[User] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Get ad recommendations for all users in a segment."""
    from app.utils.user_segmentation import UserSegmenter

    segmenter = UserSegmenter(db)
    segments = segmenter.segment_users()

    if segment_name not in segments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Segment '{segment_name}' not found. Available: {list(segments.keys())}",
        )

    user_ids = segments[segment_name]

    engine = AdRecommendationEngine(db)
    engine.load_ads()
    engine.load_users()

    results = engine.recommend_ads_for_segment(user_ids, top_n=top_n)

    return {
        "segment": segment_name,
        "users_in_segment": len(user_ids),
        "recommendations": results,
    }
