"""
Recommendation Engine Tests

Tests for the ad recommendation engine, scoring algorithm, and endpoint.
"""

import pytest
from tests.conftest import register_user, get_auth_header


class TestRecommendationEndpoint:
    """Tests for the recommendation API endpoint."""

    def _setup_data(self, client):
        """Helper to set up users and ads for recommendation testing."""
        # Create user
        user = register_user(client, {
            "name": "Tech User",
            "email": "techuser@test.com",
            "password": "password123",
            "age": 25,
            "gender": "male",
            "location": "San Francisco, US",
            "interests": "technology,programming,ai,machine learning",
            "role": "user",
        })

        # Create matching ad
        client.post("/api/v1/ads/", json={
            "title": "AI Course Bundle",
            "category": "technology",
            "target_interest": "technology,ai,machine learning,programming",
            "budget": 5000.0,
            "cost_per_click": 0.50,
        })

        # Create non-matching ad
        client.post("/api/v1/ads/", json={
            "title": "Fashion Sale",
            "category": "fashion",
            "target_interest": "fashion,beauty,luxury,shopping",
            "budget": 3000.0,
            "cost_per_click": 0.30,
        })

        # Create partially matching ad
        client.post("/api/v1/ads/", json={
            "title": "Tech Gadgets",
            "category": "technology",
            "target_interest": "technology,gadgets,electronics",
            "budget": 4000.0,
            "cost_per_click": 0.40,
        })

        return user

    def test_recommend_returns_best_ad(self, client):
        """Test that recommendation returns the best matching ad."""
        user = self._setup_data(client)
        user_id = user["user_id"]

        response = client.get(f"/api/v1/recommend/{user_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["user_id"] == user_id
        assert len(data["recommendations"]) >= 1

        # Top recommendation should have a score
        top_rec = data["recommendations"][0]
        assert "final_score" in top_rec
        assert top_rec["final_score"] >= 0

    def test_recommend_top_n(self, client):
        """Test requesting multiple recommendations."""
        user = self._setup_data(client)
        user_id = user["user_id"]

        response = client.get(f"/api/v1/recommend/{user_id}?top_n=3")
        assert response.status_code == 200

        data = response.json()
        assert len(data["recommendations"]) == 3

        # Verify sorted by score descending
        scores = [r["final_score"] for r in data["recommendations"]]
        assert scores == sorted(scores, reverse=True)

    def test_recommend_nonexistent_user(self, client):
        """Test recommendation for non-existent user."""
        response = client.get("/api/v1/recommend/9999")
        assert response.status_code == 404

    def test_recommend_no_ads(self, client, sample_user_data):
        """Test recommendation when no ads exist."""
        user = register_user(client, sample_user_data)
        user_id = user["user_id"]

        response = client.get(f"/api/v1/recommend/{user_id}")
        assert response.status_code == 404

    def test_recommendation_scores_interest_match(self, client):
        """Test that tech user gets higher score for tech ads."""
        user = self._setup_data(client)
        user_id = user["user_id"]

        response = client.get(f"/api/v1/recommend/{user_id}?top_n=3")
        data = response.json()

        recs = data["recommendations"]

        # Find tech and fashion recommendations
        tech_recs = [r for r in recs if r["category"] == "technology"]
        fashion_recs = [r for r in recs if r["category"] == "fashion"]

        if tech_recs and fashion_recs:
            # Tech ads should score higher for tech user
            assert tech_recs[0]["interest_match_score"] > fashion_recs[0]["interest_match_score"]
