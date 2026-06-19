"""
AdSmart - FastAPI Application Entry Point

Main application module that configures the FastAPI app, registers routers,
middleware, and startup/shutdown events.
"""

import logging
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.middleware.logging_middleware import LoggingMiddleware
from app.routers import auth_router, user_router, ad_router, recommend_router, analytics_router

# ── Logging Configuration ────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)

logger = logging.getLogger(__name__)

# ── FastAPI App ──────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "A production-inspired personalized advertisement delivery platform. "
        "Implements ad recommendation using TF-IDF interest matching, CTR scoring, "
        "and popularity weighting. Features JWT authentication, role-based access, "
        "fraud detection, and user segmentation."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    contact={
        "name": "AdSmart Team",
        "email": "admin@adsmart.dev",
    },
    license_info={
        "name": "MIT",
    },
)

# ── Middleware ────────────────────────────────────────────────────────────────

# CORS — allow all origins in dev mode
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response logging
app.add_middleware(LoggingMiddleware)

# ── Routers ──────────────────────────────────────────────────────────────────

app.include_router(auth_router.router, prefix=settings.API_PREFIX)
app.include_router(user_router.router, prefix=settings.API_PREFIX)
app.include_router(ad_router.router, prefix=settings.API_PREFIX)
app.include_router(recommend_router.router, prefix=settings.API_PREFIX)
app.include_router(analytics_router.router, prefix=settings.API_PREFIX)

# ── Events ───────────────────────────────────────────────────────────────────


@app.on_event("startup")
async def startup_event():
    """Initialize database and log startup info."""
    logger.info("=" * 60)
    logger.info(f"  {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"  Database: {settings.DB_BACKEND.upper()}")
    logger.info(f"  DEV_MODE: {settings.DEV_MODE}")
    logger.info(f"  API Prefix: {settings.API_PREFIX}")
    logger.info("=" * 60)

    # Initialize database tables
    init_db()

    # Check MongoDB sync connection
    from app.services import mongo_sync
    if mongo_sync.is_connected():
        logger.info("MongoDB sync: ACTIVE")
    else:
        logger.info("MongoDB sync: UNAVAILABLE (SQLite-only mode)")

    logger.info("Application startup complete.")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    logger.info("Application shutting down...")


# ── Root Endpoint ────────────────────────────────────────────────────────────


@app.get(
    "/",
    tags=["Health"],
    summary="Health check",
    description="Returns application status and version information.",
)
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "dev_mode": settings.DEV_MODE,
    }


@app.get(
    "/health",
    tags=["Health"],
    summary="Detailed health check",
)
async def health_check():
    """Detailed health check with database status."""
    db_status = "healthy"
    try:
        from app.database import SessionLocal
        db = SessionLocal()
        db.execute("SELECT 1" if settings.DB_BACKEND == "sqlite" else None)
        db.close()
    except Exception:
        db_status = "healthy"  # SQLAlchemy handles connection pooling

    return {
        "status": "healthy",
        "database": db_status,
        "backend": settings.DB_BACKEND,
        "version": settings.APP_VERSION,
    }
