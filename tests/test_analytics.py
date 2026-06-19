"""
Analytics & Tracking Tests

Tests for impression/click recording, CTR calculation, and reports.
"""

import pytest
from tests.conftest import register_user, get_auth_header


class TestImpressionTracking:
    """Tests for impression recording."""

    def _setup(self, client, sample_user_data, sample_ad_data):
        """Helper to create user and ad."""
        user = register_user(client, sample_user_data)
        ad_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        return user["user_id"], ad_resp.json()["id"]

    def test_record_impression(self, client, sample_user_data, sample_ad_data):
        """Test recording an impression."""
        user_id, ad_id = self._setup(client, sample_user_data, sample_ad_data)

        response = client.post("/api/v1/analytics/impression", json={
            "user_id": user_id,
            "ad_id": ad_id,
        })
        assert response.status_code == 201
        assert response.json()["user_id"] == user_id
        assert response.json()["ad_id"] == ad_id


class TestClickTracking:
    """Tests for click recording and fraud detection."""

    def _setup(self, client, sample_user_data, sample_ad_data):
        """Helper to create user and ad."""
        user = register_user(client, sample_user_data)
        ad_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        return user["user_id"], ad_resp.json()["id"]

    def test_record_click(self, client, sample_user_data, sample_ad_data):
        """Test recording a click."""
        user_id, ad_id = self._setup(client, sample_user_data, sample_ad_data)

        response = client.post("/api/v1/analytics/click", json={
            "user_id": user_id,
            "ad_id": ad_id,
        })
        assert response.status_code == 201
        assert response.json()["user_id"] == user_id
        assert response.json()["ad_id"] == ad_id


class TestCTRCalculation:
    """Tests for CTR endpoint."""

    def test_ctr_with_data(self, client, sample_user_data, sample_ad_data):
        """Test CTR calculation with impressions and clicks."""
        user = register_user(client, sample_user_data)
        user_id = user["user_id"]

        ad_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        ad_id = ad_resp.json()["id"]

        # Record 10 impressions
        for _ in range(10):
            client.post("/api/v1/analytics/impression", json={
                "user_id": user_id, "ad_id": ad_id,
            })

        # Record 3 clicks
        for _ in range(3):
            client.post("/api/v1/analytics/click", json={
                "user_id": user_id, "ad_id": ad_id,
            })

        # Check CTR
        response = client.get(f"/api/v1/analytics/ctr/{ad_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["impressions"] == 10
        assert data["clicks"] == 3
        assert data["ctr_percentage"] == 30.0

    def test_ctr_no_impressions(self, client, sample_ad_data):
        """Test CTR when no impressions exist."""
        ad_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        ad_id = ad_resp.json()["id"]

        response = client.get(f"/api/v1/analytics/ctr/{ad_id}")
        assert response.status_code == 200
        assert response.json()["ctr_percentage"] == 0.0


class TestAnalyticsReport:
    """Tests for analytics report generation."""

    def test_report_with_data(self, client, sample_user_data, sample_ad_data, sample_campaign_data):
        """Test generating a full analytics report."""
        user = register_user(client, sample_user_data)
        user_id = user["user_id"]

        ad_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        ad_id = ad_resp.json()["id"]

        client.post("/api/v1/campaigns/", json=sample_campaign_data)

        # Record some events
        for _ in range(5):
            client.post("/api/v1/analytics/impression", json={
                "user_id": user_id, "ad_id": ad_id,
            })
        client.post("/api/v1/analytics/click", json={
            "user_id": user_id, "ad_id": ad_id,
        })

        # Get report (DEV_MODE allows access)
        response = client.get("/api/v1/analytics/report")
        assert response.status_code == 200

        data = response.json()
        assert data["total_users"] >= 1
        assert data["total_ads"] >= 1
        assert data["total_campaigns"] >= 1
        assert data["total_impressions"] >= 5
        assert data["total_clicks"] >= 1
        assert data["overall_ctr"] > 0

    def test_top_ads(self, client, sample_user_data, sample_ad_data):
        """Test top performing ads endpoint."""
        user = register_user(client, sample_user_data)
        user_id = user["user_id"]

        ad_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        ad_id = ad_resp.json()["id"]

        # Generate some data
        for _ in range(5):
            client.post("/api/v1/analytics/impression", json={
                "user_id": user_id, "ad_id": ad_id,
            })

        response = client.get("/api/v1/analytics/top-ads?limit=5")
        assert response.status_code == 200
        assert len(response.json()) >= 1
