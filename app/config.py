"""
Application Configuration Module

Reads settings from environment variables / .env file.
Uses plain Python class with python-dotenv for maximum compatibility.
"""

import os
from dotenv import load_dotenv

# Load .env file from project root
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""

    def __init__(self):
        # ── App ──────────────────────────────────────────────────────────
        self.APP_NAME: str = os.getenv("APP_NAME", "AdSmart - Personalized Advertisement Delivery Platform")
        self.APP_VERSION: str = "1.0.0"
        self.DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"
        self.DEV_MODE: bool = os.getenv("DEV_MODE", "true").lower() == "true"

        # ── Database ─────────────────────────────────────────────────────
        self.DB_BACKEND: str = os.getenv("DB_BACKEND", "sqlite")
        self.DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./adsmart.db")
        self.MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        self.MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "adsmart")

        # ── JWT Authentication ───────────────────────────────────────────
        self.SECRET_KEY: str = os.getenv("SECRET_KEY", "adsmart-dev-secret-key-2024-not-for-production")
        self.ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
        self.ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

        # ── API ──────────────────────────────────────────────────────────
        self.API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:8000")
        self.API_PREFIX: str = os.getenv("API_PREFIX", "/api/v1")


# Global settings instance
settings = Settings()
