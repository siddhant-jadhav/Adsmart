"""
User Management Tests

Tests for user registration, authentication, CRUD operations, and RBAC.
"""

import pytest
from tests.conftest import register_user, get_auth_header


class TestUserRegistration:
    """Tests for user registration endpoint."""

    def test_register_user_success(self, client, sample_user_data):
        """Test successful user registration."""
        response = client.post("/api/v1/auth/register", json=sample_user_data)
        assert response.status_code == 201

        data = response.json()
        assert "access_token" in data
        assert data["email"] == sample_user_data["email"]
        assert data["role"] == "user"
        assert data["token_type"] == "bearer"

    def test_register_duplicate_email(self, client, sample_user_data):
        """Test that duplicate email registration fails."""
        # Register first user
        client.post("/api/v1/auth/register", json=sample_user_data)

        # Attempt duplicate
        response = client.post("/api/v1/auth/register", json=sample_user_data)
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    def test_register_admin_user(self, client, sample_admin_data):
        """Test admin user registration."""
        response = client.post("/api/v1/auth/register", json=sample_admin_data)
        assert response.status_code == 201
        assert response.json()["role"] == "admin"


class TestUserLogin:
    """Tests for user login endpoint."""

    def test_login_success(self, client, sample_user_data):
        """Test successful login."""
        # Register first
        client.post("/api/v1/auth/register", json=sample_user_data)

        # Login
        response = client.post("/api/v1/auth/login", json={
            "email": sample_user_data["email"],
            "password": sample_user_data["password"],
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_login_wrong_password(self, client, sample_user_data):
        """Test login with wrong password."""
        client.post("/api/v1/auth/register", json=sample_user_data)

        response = client.post("/api/v1/auth/login", json={
            "email": sample_user_data["email"],
            "password": "wrongpassword",
        })
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client):
        """Test login with non-existent email."""
        response = client.post("/api/v1/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "password123",
        })
        assert response.status_code == 401


class TestUserCRUD:
    """Tests for user CRUD operations."""

    def test_get_user_by_id(self, client, sample_user_data):
        """Test fetching a user by ID."""
        reg = register_user(client, sample_user_data)
        user_id = reg["user_id"]

        response = client.get(f"/api/v1/users/{user_id}")
        assert response.status_code == 200
        assert response.json()["name"] == sample_user_data["name"]

    def test_update_user(self, client, sample_user_data):
        """Test updating a user profile."""
        reg = register_user(client, sample_user_data)
        user_id = reg["user_id"]

        response = client.put(f"/api/v1/users/{user_id}", json={
            "name": "Updated Name",
            "interests": "cooking,travel",
        })
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"
        assert response.json()["interests"] == "cooking,travel"

    def test_get_nonexistent_user(self, client):
        """Test fetching a non-existent user."""
        response = client.get("/api/v1/users/9999")
        assert response.status_code == 404

    def test_list_users(self, client, sample_user_data, sample_admin_data):
        """Test listing all users (requires admin)."""
        # Register admin
        register_user(client, sample_admin_data)

        # Register regular user
        register_user(client, {**sample_user_data, "email": "user2@test.com"})

        # List users (DEV_MODE allows unauthenticated access)
        response = client.get("/api/v1/users/")
        assert response.status_code == 200
        assert response.json()["total"] >= 2
