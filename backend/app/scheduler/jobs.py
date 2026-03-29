"""Scheduler jobs — can be triggered via cron endpoints or APScheduler."""

import logging
import asyncio
from app.database import async_session

logger = logging.getLogger(__name__)


async def run_daily_nav_update():
    """Update simulated NAV for all funds."""
    import random
    from sqlalchemy import select
    from app.models.investment import Fund

    async with async_session() as db:
        result = await db.execute(select(Fund).where(Fund.is_active == True))
        funds = result.scalars().all()
        for fund in funds:
            change = random.uniform(-0.02, 0.03)
            fund.simulated_nav = max(1.0, round(float(fund.simulated_nav) * (1 + change), 4))
        await db.commit()
        logger.info(f"Updated NAV for {len(funds)} funds")


async def run_vault_sweep():
    """28-day vault auto-sweep job."""
    from app.routers.admin import run_vault_sweep as sweep
    async with async_session() as db:
        result = await sweep(db)
        await db.commit()
        logger.info(f"Vault sweep: {result}")


async def run_leaderboard_recalc():
    """Recalculate leaderboard for all leagues."""
    from app.services.leaderboard_service import recalculate_leaderboard
    async with async_session() as db:
        await recalculate_leaderboard(db)
        await db.commit()
        logger.info("Leaderboard recalculated")
