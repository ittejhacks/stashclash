"""Admin router — cron jobs and seed data."""

import random

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.vault import VaultSummary, VaultTransaction
from app.models.investment import Fund, Investment
from app.services.leaderboard_service import recalculate_leaderboard, get_current_cycle_number, get_cycle_dates
from app.config import get_settings

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/cron/sweep")
async def run_vault_sweep(db: AsyncSession = Depends(get_db)):
    """
    28-day vault auto-sweep: move 80% of vault balance to investment.
    Endpoint for cron trigger (Railway cron / external scheduler).
    """
    settings = get_settings()

    # Get all vault summaries eligible for sweep
    result = await db.execute(select(VaultSummary).where(VaultSummary.total_balance > 0))
    summaries = result.scalars().all()

    swept_count = 0
    for summary in summaries:
        # Check cycle age
        from datetime import datetime, timezone, timedelta
        if summary.cycle_start:
            cycle_age = (datetime.now(timezone.utc) - summary.cycle_start.replace(tzinfo=timezone.utc if summary.cycle_start.tzinfo is None else summary.cycle_start.tzinfo)).days
            if cycle_age < settings.vault_sweep_days:
                continue

        balance = float(summary.total_balance)
        sweep_amount = round(balance * 0.80, 2)
        if sweep_amount < 10:
            continue

        # Find a fund to invest in (pick a random active fund)
        fund_result = await db.execute(select(Fund).where(Fund.is_active == True).limit(1))
        fund = fund_result.scalar_one_or_none()
        if not fund:
            continue

        # Create auto-sweep transaction
        tx = VaultTransaction(
            user_id=summary.user_id,
            amount=sweep_amount,
            type="auto_sweep",
            status="completed",
        )
        db.add(tx)

        # Create investment
        nav = float(fund.simulated_nav)
        units = round(sweep_amount / nav, 6) if nav > 0 else 0

        investment = Investment(
            user_id=summary.user_id,
            fund_id=fund.id,
            amount=sweep_amount,
            units=units,
            type="auto_sweep",
            status="executed",
            current_value=sweep_amount,
            executed_at=datetime.now(timezone.utc),
        )
        db.add(investment)

        # Update vault
        summary.total_balance = balance - sweep_amount
        summary.cycle_start = datetime.now(timezone.utc)  # Reset cycle
        summary.save_count_current_cycle = 0

        swept_count += 1

    await db.flush()
    return {"swept_users": swept_count}


@router.post("/cron/reset")
async def run_leaderboard_reset(db: AsyncSession = Depends(get_db)):
    """
    Recalculate leaderboard rankings for all leagues.
    Called every 60 days or on demand.
    """
    await recalculate_leaderboard(db)
    cycle = get_current_cycle_number()
    return {"status": "recalculated", "cycle_number": cycle}


@router.post("/cron/nav-update")
async def update_nav(db: AsyncSession = Depends(get_db)):
    """
    Daily NAV update — random walk simulation.
    nav = nav × (1 + random(-0.02, 0.03))
    """
    result = await db.execute(select(Fund).where(Fund.is_active == True))
    funds = result.scalars().all()

    for fund in funds:
        change = random.uniform(-0.02, 0.03)
        new_nav = round(float(fund.simulated_nav) * (1 + change), 4)
        fund.simulated_nav = max(1.0, new_nav)  # NAV floor at ₹1

    await db.flush()
    return {"updated_funds": len(funds)}


@router.post("/seed")
async def seed_demo_data(db: AsyncSession = Depends(get_db)):
    """Seed demo funds and test data."""
    from app.seed.seed_data import seed_all
    result = await seed_all(db)
    return result
