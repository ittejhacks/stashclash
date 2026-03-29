"""Wrapped service — generates end-of-cycle summaries."""

from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.vault import VaultSummary, VaultTransaction
from app.models.investment import Investment, Fund
from app.models.leaderboard import LeaderboardEntry, Streak
from app.models.notification import WrappedSnapshot
from app.services.leaderboard_service import get_current_cycle_number
from app.engine.tier import get_tier_info


async def generate_wrapped(db: AsyncSession, user: User) -> dict:
    """Generate wrapped summary for the current cycle."""
    cycle = get_current_cycle_number()

    # Vault stats
    vault_result = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user.id))
    vault = vault_result.scalar_one_or_none()
    total_saved = float(vault.total_saved_lifetime) if vault else 0.0

    # Investment total
    inv_result = await db.execute(
        select(func.sum(Investment.amount))
        .where(Investment.user_id == user.id)
    )
    total_invested = float(inv_result.scalar() or 0)

    # Best streak
    streak_result = await db.execute(select(Streak).where(Streak.user_id == user.id))
    streak = streak_result.scalar_one_or_none()
    best_streak = streak.longest_streak if streak else 0

    # Rank
    lb_result = await db.execute(
        select(LeaderboardEntry)
        .where(LeaderboardEntry.user_id == user.id, LeaderboardEntry.cycle_number == cycle)
    )
    lb_entry = lb_result.scalar_one_or_none()
    final_rank = lb_entry.rank if lb_entry else None

    # Top fund
    top_fund_result = await db.execute(
        select(Fund.name)
        .join(Investment, Investment.fund_id == Fund.id)
        .where(Investment.user_id == user.id, Investment.status == "executed")
        .order_by(Investment.amount.desc())
        .limit(1)
    )
    top_fund = top_fund_result.scalar_one_or_none()

    tier_info = get_tier_info(user.tier)

    # Generate highlight text
    highlights = {
        "broke_era": f"You saved ₹{total_saved:,.0f} this cycle. Every rupee matters, keep going 💪",
        "grinding": f"₹{total_saved:,.0f} saved and a {best_streak}-day streak? The grind is real 🫡",
        "building_different": f"₹{total_saved:,.0f} saved, rank #{final_rank or '?'}. You're building different 🧱",
        "quietly_wealthy": f"₹{total_saved:,.0f} saved, investing like a pro. Silent flex mode 🤫",
        "legacy_mode": f"₹{total_saved:,.0f} saved. Generational wealth behavior. You're the blueprint 👑",
    }
    highlight = highlights.get(user.tier, f"You saved ₹{total_saved:,.0f} this cycle!")

    wrapped_data = {
        "cycle_number": cycle,
        "total_saved": total_saved,
        "total_invested": total_invested,
        "best_streak": best_streak,
        "final_rank": final_rank,
        "final_tier": user.tier,
        "top_fund": top_fund,
        "drip_score": user.drip_score,
        "league": user.league or "pocket",
        "highlight": highlight,
    }

    # Store snapshot
    snapshot = WrappedSnapshot(
        user_id=user.id,
        cycle_number=cycle,
        data=wrapped_data,
    )
    db.add(snapshot)
    await db.flush()

    return wrapped_data


async def get_wrapped_history(db: AsyncSession, user_id: UUID) -> list[dict]:
    """Get past wrapped snapshots."""
    result = await db.execute(
        select(WrappedSnapshot)
        .where(WrappedSnapshot.user_id == user_id)
        .order_by(WrappedSnapshot.cycle_number.desc())
    )
    snapshots = result.scalars().all()
    return [s.data for s in snapshots]
