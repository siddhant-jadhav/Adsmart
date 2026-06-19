"""
Ad Recommendation Engine

Core ML-powered module that matches users with the most relevant advertisements.
Uses TF-IDF vectorization and cosine similarity for interest matching,
combined with CTR and popularity scoring.

Scoring Formula:
    score = 0.5 * interest_match + 0.3 * ctr_score + 0.2 * popularity_score
"""

import logging
from typing import Optional, List, Dict, Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.user import User
from app.models.advertisement import Advertisement
from app.models.impression import Impression
from app.models.click import Click

logger = logging.getLogger(__name__)


class AdRecommendationEngine:
    """
    Advertisement Recommendation Engine.

    Implements a weighted scoring algorithm to rank ads for each user based on:
    1. Interest similarity (TF-IDF + Cosine Similarity) — weight: 0.5
    2. Historical Click-Through Rate — weight: 0.3
    3. Ad popularity (impression volume) — weight: 0.2

    Usage:
        engine = AdRecommendationEngine(db)
        engine.load_ads()
        engine.load_users()
        recommendation = engine.recommend_ad(user_id=1)
    """

    # Scoring weights
    WEIGHT_INTEREST: float = 0.5
    WEIGHT_CTR: float = 0.3
    WEIGHT_POPULARITY: float = 0.2

    def __init__(self, db: Session):
        """
        Initialize the recommendation engine.

        Args:
            db: SQLAlchemy database session.
        """
        self.db = db
        self.ads: List[Advertisement] = []
        self.users: Dict[int, User] = {}
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self._ad_impressions: Dict[int, int] = {}
        self._ad_clicks: Dict[int, int] = {}
        self._max_impressions: int = 1  # Avoid division by zero

    def load_ads(self) -> List[Advertisement]:
        """
        Load all active advertisements from the database.

        Returns:
            List of active Advertisement objects.
        """
        self.ads = self.db.query(Advertisement).filter(
            Advertisement.is_active == 1
        ).all()

        # Pre-compute impression and click counts for each ad
        for ad in self.ads:
            imp_count = self.db.query(func.count(Impression.id)).filter(
                Impression.ad_id == ad.id
            ).scalar() or 0

            click_count = self.db.query(func.count(Click.id)).filter(
                Click.ad_id == ad.id
            ).scalar() or 0

            self._ad_impressions[ad.id] = imp_count
            self._ad_clicks[ad.id] = click_count

        self._max_impressions = max(self._ad_impressions.values()) if self._ad_impressions else 1

        logger.info(f"Loaded {len(self.ads)} active advertisements")
        return self.ads

    def load_users(self) -> Dict[int, User]:
        """
        Load all users from the database into a lookup dict.

        Returns:
            Dictionary mapping user_id to User object.
        """
        all_users = self.db.query(User).all()
        self.users = {user.id: user for user in all_users}
        logger.info(f"Loaded {len(self.users)} users")
        return self.users

    def _calculate_interest_match(self, user: User, ad: Advertisement) -> float:
        """
        Calculate interest similarity between user and ad using TF-IDF + Cosine Similarity.

        Converts user interests and ad target interests into TF-IDF vectors,
        then computes cosine similarity.

        Args:
            user: User object with interests.
            ad: Advertisement object with target_interest.

        Returns:
            Similarity score between 0.0 and 1.0.
        """
        user_interests = user.interests or ""
        ad_interests = ad.target_interest or ""

        if not user_interests.strip() or not ad_interests.strip():
            return 0.0

        try:
            # Combine into corpus for TF-IDF vectorization
            corpus = [user_interests, ad_interests]
            tfidf_matrix = self.vectorizer.fit_transform(corpus)

            # Compute cosine similarity between user and ad vectors
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            return float(similarity[0][0])
        except Exception as e:
            logger.warning(f"Interest matching error: {e}")
            return 0.0

    def _calculate_ctr_score(self, ad_id: int) -> float:
        """
        Calculate normalized CTR score for an advertisement.

        CTR = clicks / impressions, normalized to [0, 1].

        Args:
            ad_id: Advertisement ID.

        Returns:
            CTR score between 0.0 and 1.0.
        """
        impressions = self._ad_impressions.get(ad_id, 0)
        clicks = self._ad_clicks.get(ad_id, 0)

        if impressions == 0:
            return 0.0

        # CTR capped at 1.0
        return min(clicks / impressions, 1.0)

    def _calculate_popularity_score(self, ad_id: int) -> float:
        """
        Calculate normalized popularity score based on impression volume.

        Popularity = ad_impressions / max_impressions_across_all_ads.

        Args:
            ad_id: Advertisement ID.

        Returns:
            Popularity score between 0.0 and 1.0.
        """
        impressions = self._ad_impressions.get(ad_id, 0)
        return impressions / self._max_impressions if self._max_impressions > 0 else 0.0

    def calculate_score(self, user: User, ad: Advertisement) -> Dict[str, float]:
        """
        Calculate the weighted recommendation score for a user-ad pair.

        Formula:
            score = 0.5 * interest_match + 0.3 * ctr_score + 0.2 * popularity_score

        Args:
            user: User object.
            ad: Advertisement object.

        Returns:
            Dictionary with individual scores and the final weighted score.
        """
        interest_match = self._calculate_interest_match(user, ad)
        ctr_score = self._calculate_ctr_score(ad.id)
        popularity_score = self._calculate_popularity_score(ad.id)

        # Weighted combination
        final_score = (
            self.WEIGHT_INTEREST * interest_match
            + self.WEIGHT_CTR * ctr_score
            + self.WEIGHT_POPULARITY * popularity_score
        )

        return {
            "interest_match": round(interest_match, 4),
            "ctr_score": round(ctr_score, 4),
            "popularity_score": round(popularity_score, 4),
            "final_score": round(final_score, 4),
        }

    def recommend_ad(
        self,
        user_id: int,
        top_n: int = 1,
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Recommend the best advertisement(s) for a given user.

        Scores all active ads against the user's profile and returns
        the top-N highest scoring ads.

        Args:
            user_id: ID of the user to recommend ads for.
            top_n: Number of top recommendations to return.

        Returns:
            List of dicts with ad info and scores, sorted by score descending.
            None if user not found or no ads available.
        """
        # Ensure data is loaded
        if not self.ads:
            self.load_ads()
        if not self.users:
            self.load_users()

        user = self.users.get(user_id)
        if user is None:
            # Try fetching directly from DB
            user = self.db.query(User).filter(User.id == user_id).first()
            if user is None:
                logger.warning(f"User {user_id} not found for recommendation")
                return None

        if not self.ads:
            logger.warning("No active ads available for recommendation")
            return None

        # Score all ads for this user
        scored_ads = []
        for ad in self.ads:
            scores = self.calculate_score(user, ad)
            scored_ads.append({
                "ad_id": ad.id,
                "title": ad.title,
                "description": ad.description,
                "category": ad.category,
                "target_interest": ad.target_interest,
                "budget": ad.budget,
                "cost_per_click": ad.cost_per_click,
                "image_url": ad.image_url,
                "landing_url": ad.landing_url,
                "is_active": bool(ad.is_active),
                "interest_match_score": scores["interest_match"],
                "ctr_score": scores["ctr_score"],
                "popularity_score": scores["popularity_score"],
                "final_score": scores["final_score"],
            })

        # Sort by final score descending
        scored_ads.sort(key=lambda x: x["final_score"], reverse=True)

        logger.info(
            f"Recommended {top_n} ad(s) for user {user_id}. "
            f"Top score: {scored_ads[0]['final_score'] if scored_ads else 'N/A'}"
        )

        return scored_ads[:top_n]

    def recommend_ads_for_segment(
        self,
        user_ids: List[int],
        top_n: int = 3,
    ) -> Dict[int, List[Dict[str, Any]]]:
        """
        Batch recommend ads for a segment of users.

        Args:
            user_ids: List of user IDs in the segment.
            top_n: Number of recommendations per user.

        Returns:
            Dict mapping user_id to their top-N ad recommendations.
        """
        results = {}
        for uid in user_ids:
            recs = self.recommend_ad(uid, top_n=top_n)
            if recs:
                results[uid] = recs
        return results
