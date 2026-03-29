"""StashClash API — FastAPI application factory."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import engine
from app.models import Base

# Import all routers
from app.routers import (
    auth,
    onboarding,
    dashboard,
    vault,
    roundups,
    transactions,
    investments,
    funds,
    ai,
    leaderboard,
    squads,
    wrapped,
    notifications,
    users,
    admin,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info(f"🚀 Starting {settings.app_name} [{settings.environment}]")

    # Create tables if they don't exist (dev convenience — use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Database tables ready")

    # Auto-seed funds on startup in dev mode
    if settings.environment == "development":
        from app.database import async_session
        from app.seed.seed_data import seed_all
        async with async_session() as db:
            result = await seed_all(db)
            await db.commit()
            if result.get("funds_created", 0) > 0:
                logger.info(f"🌱 Seeded {result['funds_created']} demo funds")

    yield

    # Cleanup
    await engine.dispose()
    logger.info("👋 Shutdown complete")


app = FastAPI(
    title=settings.app_name,
    description="Gen Z savings & investing game — hackathon MVP",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow all in development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount all routers under /api/v1
API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(onboarding.router, prefix=API_PREFIX)
app.include_router(dashboard.router, prefix=API_PREFIX)
app.include_router(vault.router, prefix=API_PREFIX)
app.include_router(roundups.router, prefix=API_PREFIX)
app.include_router(transactions.router, prefix=API_PREFIX)
app.include_router(investments.router, prefix=API_PREFIX)
app.include_router(funds.router, prefix=API_PREFIX)
app.include_router(ai.router, prefix=API_PREFIX)
app.include_router(leaderboard.router, prefix=API_PREFIX)
app.include_router(squads.router, prefix=API_PREFIX)
app.include_router(wrapped.router, prefix=API_PREFIX)
app.include_router(notifications.router, prefix=API_PREFIX)
app.include_router(users.router, prefix=API_PREFIX)
app.include_router(admin.router, prefix=API_PREFIX)


@app.get("/")
async def root():
    return {
        "app": settings.app_name,
        "status": "running",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
