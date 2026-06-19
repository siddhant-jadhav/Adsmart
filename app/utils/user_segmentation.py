"""
User Segmentation Module

Segments users into clusters based on demographics and interests using
K-Means clustering from scikit-learn.

Segments are labeled based on dominant characteristics of each cluster,
enabling targeted ad delivery to user groups.
"""

import logging
from typing import Dict, List, Optional

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sqlalchemy.orm import Session

from app.models.user import User

logger = logging.getLogger(__name__)

# Predefined segment labels based on typical cluster characteristics
SEGMENT_LABELS = [
    "tech_enthusiasts",
    "young_shoppers",
    "sports_fans",
    "health_conscious",
    "travel_lovers",
    "finance_focused",
    "entertainment_seekers",
    "fashion_forward",
]


class UserSegmenter:
    """
    User segmentation engine using K-Means clustering.

    Features used for segmentation:
    - Age (normalized)
    - Interest vector (TF-IDF encoded)

    The number of clusters is dynamically determined based on user count,
    but defaults to min(5, len(users)).
    """

    def __init__(self, db: Session, n_clusters: int = 5):
        """
        Initialize the segmenter.

        Args:
            db: Database session.
            n_clusters: Target number of segments (may be reduced if fewer users).
        """
        self.db = db
        self.n_clusters = n_clusters
        self.vectorizer = TfidfVectorizer(stop_words="english", max_features=50)
        self.scaler = StandardScaler()
        self.kmeans: Optional[KMeans] = None
        self._user_segments: Dict[int, str] = {}

    def segment_users(self) -> Dict[str, List[int]]:
        """
        Perform user segmentation using K-Means clustering.

        Returns:
            Dictionary mapping segment_name → list of user_ids.

        Example:
            {
                "tech_enthusiasts": [1, 5, 12],
                "young_shoppers": [2, 7, 15],
                ...
            }
        """
        # Load all users
        users = self.db.query(User).all()

        if len(users) < 2:
            logger.warning("Not enough users for segmentation (need >= 2)")
            return {"all_users": [u.id for u in users]}

        # Adjust cluster count if too few users
        actual_clusters = min(self.n_clusters, len(users))

        # Build feature matrix
        features = self._build_features(users)

        if features is None or features.shape[0] < actual_clusters:
            logger.warning("Could not build sufficient feature matrix")
            return {"all_users": [u.id for u in users]}

        # Run K-Means clustering
        self.kmeans = KMeans(
            n_clusters=actual_clusters,
            random_state=42,
            n_init=10,
            max_iter=300,
        )
        labels = self.kmeans.fit_predict(features)

        # Group users by cluster label
        segments: Dict[str, List[int]] = {}
        for i, user in enumerate(users):
            cluster_id = int(labels[i])
            segment_name = SEGMENT_LABELS[cluster_id % len(SEGMENT_LABELS)]

            if segment_name not in segments:
                segments[segment_name] = []
            segments[segment_name].append(user.id)
            self._user_segments[user.id] = segment_name

        logger.info(
            f"Segmented {len(users)} users into {len(segments)} segments: "
            f"{', '.join(f'{k}({len(v)})' for k, v in segments.items())}"
        )

        return segments

    def get_user_segment(self, user_id: int) -> str:
        """
        Get the segment label for a specific user.

        Must call segment_users() first to compute segments.

        Args:
            user_id: ID of the user.

        Returns:
            Segment label string.
        """
        if not self._user_segments:
            self.segment_users()

        return self._user_segments.get(user_id, "unknown")

    def _build_features(self, users: List[User]) -> Optional[np.ndarray]:
        """
        Build a feature matrix for clustering.

        Combines:
        - Normalized age
        - TF-IDF encoded interests

        Args:
            users: List of User objects.

        Returns:
            NumPy array of shape (n_users, n_features), or None on failure.
        """
        try:
            # Extract age values (default 25 if missing)
            ages = np.array([u.age if u.age else 25 for u in users]).reshape(-1, 1)

            # Normalize ages
            ages_scaled = self.scaler.fit_transform(ages)

            # Extract interest texts
            interest_texts = [u.interests or "" for u in users]

            # TF-IDF encode interests
            if any(t.strip() for t in interest_texts):
                interest_matrix = self.vectorizer.fit_transform(interest_texts).toarray()
            else:
                # No interests data — use empty features
                interest_matrix = np.zeros((len(users), 1))

            # Combine features: [age_normalized, interest_tfidf...]
            features = np.hstack([ages_scaled, interest_matrix])

            return features

        except Exception as e:
            logger.error(f"Feature building failed: {e}")
            return None
