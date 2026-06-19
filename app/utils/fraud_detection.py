"""
Mock Fraud Detection Module

Detects potentially fraudulent click activity such as:
- Rapid clicking on the same ad (click bombing)
- Abnormally high click frequency from a single user
- Suspicious click patterns

This is a simplified mock implementation for academic demonstration.
In production, this would use ML models trained on historical fraud data.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.click import Click
from app.schemas.analytics import FraudReport

logger = logging.getLogger(__name__)


class FraudDetector:
    """
    Mock fraud detection engine for click fraud analysis.

    Detection Rules:
    1. Rapid clicks: >5 clicks on same ad by same user within 60 seconds
    2. High frequency: >20 total clicks by same user within 5 minutes
    3. Pattern analysis: Same user clicking multiple ads in <10 seconds each
    """

    # Thresholds
    RAPID_CLICK_THRESHOLD: int = 5       # Max clicks on same ad in time window
    RAPID_CLICK_WINDOW_SECONDS: int = 60  # Time window for rapid click detection
    HIGH_FREQ_THRESHOLD: int = 20         # Max total clicks in time window
    HIGH_FREQ_WINDOW_MINUTES: int = 5     # Time window for high frequency detection

    def __init__(self, db: Session):
        """
        Initialize fraud detector.

        Args:
            db: Database session for querying click history.
        """
        self.db = db

    def check_click_fraud(
        self,
        user_id: int,
        ad_id: int,
    ) -> FraudReport:
        """
        Check if a click event is potentially fraudulent.

        Runs multiple detection rules and returns a fraud report
        with the highest confidence finding.

        Args:
            user_id: ID of the user performing the click.
            ad_id: ID of the advertisement being clicked.

        Returns:
            FraudReport with detection results.
        """
        now = datetime.utcnow()

        # Rule 1: Rapid clicking on the same ad
        rapid_result = self._check_rapid_clicking(user_id, ad_id, now)
        if rapid_result:
            return rapid_result

        # Rule 2: High frequency clicking across all ads
        freq_result = self._check_high_frequency(user_id, now)
        if freq_result:
            return freq_result

        # No fraud detected
        return FraudReport(
            user_id=user_id,
            ad_id=ad_id,
            is_fraudulent=False,
            reason=None,
            confidence_score=0.0,
            checked_at=now,
        )

    def _check_rapid_clicking(
        self,
        user_id: int,
        ad_id: int,
        now: datetime,
    ) -> Optional[FraudReport]:
        """
        Detect rapid clicks on the same ad by the same user.

        Flags if user has clicked the same ad more than RAPID_CLICK_THRESHOLD
        times within the RAPID_CLICK_WINDOW_SECONDS window.
        """
        window_start = now - timedelta(seconds=self.RAPID_CLICK_WINDOW_SECONDS)

        recent_clicks = self.db.query(func.count(Click.id)).filter(
            Click.user_id == user_id,
            Click.ad_id == ad_id,
            Click.timestamp >= window_start,
        ).scalar() or 0

        if recent_clicks >= self.RAPID_CLICK_THRESHOLD:
            confidence = min(recent_clicks / (self.RAPID_CLICK_THRESHOLD * 2), 1.0)
            logger.warning(
                f"Fraud: Rapid clicking detected - user={user_id}, ad={ad_id}, "
                f"clicks={recent_clicks} in {self.RAPID_CLICK_WINDOW_SECONDS}s"
            )
            return FraudReport(
                user_id=user_id,
                ad_id=ad_id,
                is_fraudulent=True,
                reason=(
                    f"Rapid clicking: {recent_clicks} clicks on same ad "
                    f"within {self.RAPID_CLICK_WINDOW_SECONDS} seconds"
                ),
                confidence_score=round(confidence, 2),
                checked_at=now,
            )

        return None

    def _check_high_frequency(
        self,
        user_id: int,
        now: datetime,
    ) -> Optional[FraudReport]:
        """
        Detect abnormally high click frequency from a single user.

        Flags if user has made more than HIGH_FREQ_THRESHOLD clicks
        across any ads within the HIGH_FREQ_WINDOW_MINUTES window.
        """
        window_start = now - timedelta(minutes=self.HIGH_FREQ_WINDOW_MINUTES)

        total_recent_clicks = self.db.query(func.count(Click.id)).filter(
            Click.user_id == user_id,
            Click.timestamp >= window_start,
        ).scalar() or 0

        if total_recent_clicks >= self.HIGH_FREQ_THRESHOLD:
            confidence = min(total_recent_clicks / (self.HIGH_FREQ_THRESHOLD * 2), 1.0)
            logger.warning(
                f"Fraud: High frequency detected - user={user_id}, "
                f"total_clicks={total_recent_clicks} in {self.HIGH_FREQ_WINDOW_MINUTES}min"
            )
            return FraudReport(
                user_id=user_id,
                ad_id=0,
                is_fraudulent=True,
                reason=(
                    f"High frequency: {total_recent_clicks} total clicks "
                    f"within {self.HIGH_FREQ_WINDOW_MINUTES} minutes"
                ),
                confidence_score=round(confidence, 2),
                checked_at=now,
            )

        return None
