"""
Test Configuration

Shared fixtures and test database setup for all test modules.
"""

import os
import sys
import pytest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

# ── Test Database ────────────────────────────────────────────────────────────

TEST_DATABASE_URL = "sqlite:///./test_adsmart.db"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


def override_get_db():
    """Override the DB dependency for tests."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Override the dependency
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Create fresh tables for each test function."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


@pytest.fixture
def db():
    """Database session for direct DB operations in tests."""
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def sample_user_data():
    """Sample user registration data."""
    return {
        "name": "Test User",
        "email": "test@example.com",
        "password": "testpassword123",
        "age": 28,
        "gender": "male",
        "location": "Test City, US",
        "interests": "technology,sports,music",
        "role": "user",
    }


@pytest.fixture
def sample_admin_data():
    """Sample admin registration data."""
    return {
        "name": "Admin User",
        "email": "admin@test.com",
        "password": "adminpassword123",
        "age": 35,
        "gender": "male",
        "location": "HQ",
        "interests": "technology,management",
        "role": "admin",
    }


@pytest.fixture
def sample_ad_data():
    """Sample advertisement data."""
    return {
        "title": "Test Advertisement",
        "description": "This is a test ad for unit testing.",
        "category": "technology",
        "target_interest": "technology,programming,ai",
        "budget": 5000.0,
        "cost_per_click": 0.50,
    }


@pytest.fixture
def sample_campaign_data():
    """Sample campaign data."""
    return {
        "advertiser_name": "Test Corp",
        "campaign_name": "Test Campaign",
        "budget": 10000.0,
    }


def register_user(client: TestClient, user_data: dict) -> dict:
    """Helper to register a user and return token response."""
    response = client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 201
    return response.json()


def get_auth_header(token: str) -> dict:
    """Helper to create Authorization header."""
    return {"Authorization": f"Bearer {token}"}
