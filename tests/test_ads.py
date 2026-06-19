"""
Advertisement & Campaign Tests

Tests for ad/campaign CRUD operations and filtering.
"""

import pytest
from tests.conftest import register_user, get_auth_header


class TestAdvertisementCRUD:
    """Tests for advertisement CRUD operations."""

    def test_create_ad(self, client, sample_ad_data):
        """Test creating an advertisement."""
        response = client.post("/api/v1/ads/", json=sample_ad_data)
        assert response.status_code == 201

        data = response.json()
        assert data["title"] == sample_ad_data["title"]
        assert data["category"] == sample_ad_data["category"]
        assert data["budget"] == sample_ad_data["budget"]
        assert data["is_active"] is True

    def test_get_ad(self, client, sample_ad_data):
        """Test fetching an advertisement by ID."""
        create_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        ad_id = create_resp.json()["id"]

        response = client.get(f"/api/v1/ads/{ad_id}")
        assert response.status_code == 200
        assert response.json()["title"] == sample_ad_data["title"]

    def test_list_ads(self, client, sample_ad_data):
        """Test listing advertisements."""
        # Create multiple ads
        client.post("/api/v1/ads/", json=sample_ad_data)
        client.post("/api/v1/ads/", json={
            **sample_ad_data,
            "title": "Second Ad",
            "category": "sports",
        })

        response = client.get("/api/v1/ads/")
        assert response.status_code == 200
        assert response.json()["total"] == 2

    def test_list_ads_filter_by_category(self, client, sample_ad_data):
        """Test filtering ads by category."""
        client.post("/api/v1/ads/", json=sample_ad_data)
        client.post("/api/v1/ads/", json={
            **sample_ad_data,
            "title": "Sports Ad",
            "category": "sports",
            "target_interest": "sports,fitness",
        })

        response = client.get("/api/v1/ads/?category=technology")
        assert response.status_code == 200
        assert response.json()["total"] == 1
        assert response.json()["advertisements"][0]["category"] == "technology"

    def test_update_ad(self, client, sample_ad_data):
        """Test updating an advertisement."""
        create_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        ad_id = create_resp.json()["id"]

        response = client.put(f"/api/v1/ads/{ad_id}", json={
            "title": "Updated Title",
            "budget": 9999.99,
        })
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"
        assert response.json()["budget"] == 9999.99

    def test_delete_ad(self, client, sample_ad_data):
        """Test deleting an advertisement."""
        create_resp = client.post("/api/v1/ads/", json=sample_ad_data)
        ad_id = create_resp.json()["id"]

        response = client.delete(f"/api/v1/ads/{ad_id}")
        assert response.status_code == 204

        # Verify deleted
        get_resp = client.get(f"/api/v1/ads/{ad_id}")
        assert get_resp.status_code == 404

    def test_get_nonexistent_ad(self, client):
        """Test fetching a non-existent ad."""
        response = client.get("/api/v1/ads/9999")
        assert response.status_code == 404


class TestCampaignCRUD:
    """Tests for campaign CRUD operations."""

    def test_create_campaign(self, client, sample_campaign_data):
        """Test creating a campaign."""
        response = client.post("/api/v1/campaigns/", json=sample_campaign_data)
        assert response.status_code == 201

        data = response.json()
        assert data["campaign_name"] == sample_campaign_data["campaign_name"]
        assert data["budget"] == sample_campaign_data["budget"]
        assert data["spent"] == 0.0

    def test_list_campaigns(self, client, sample_campaign_data):
        """Test listing campaigns."""
        client.post("/api/v1/campaigns/", json=sample_campaign_data)
        client.post("/api/v1/campaigns/", json={
            **sample_campaign_data,
            "campaign_name": "Second Campaign",
        })

        response = client.get("/api/v1/campaigns/")
        assert response.status_code == 200
        assert response.json()["total"] == 2

    def test_get_campaign(self, client, sample_campaign_data):
        """Test fetching a campaign by ID."""
        create_resp = client.post("/api/v1/campaigns/", json=sample_campaign_data)
        campaign_id = create_resp.json()["id"]

        response = client.get(f"/api/v1/campaigns/{campaign_id}")
        assert response.status_code == 200
        assert response.json()["campaign_name"] == sample_campaign_data["campaign_name"]
