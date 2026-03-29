"""Dashboard router — aggregated single-screen data."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.vault import VaultSummary
from app.models.leaderboard import Streak, ScoreHistory, LeaderboardEntry
from app.schemas.dashboard import DashboardResponse, StreakInfo, MiniLeaderboardEntry
from app.services.invest_service import get_portfolio
from app.services.leaderboard_service import get_current_cycle_number
from app.engine.future_value import estimate_future_value, estimate_age_from_persona

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardResponse)
async def get_dashboard(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get aggregated dashboard data for the home screen."""

    # Vault
    vault_result = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user.id))
    vault = vault_result.scalar_one_or_none()

    vault_balance = float(vault.total_balance) if vault else 0.0
    total_saved = float(vault.total_saved_lifetime) if vault else 0.0
    save_count = vault.save_count_current_cycle if vault else 0

    # Streak
    streak_result = await db.execute(select(Streak).where(Streak.user_id == user.id))
    streak = streak_result.scalar_one_or_none()
    streak_info = StreakInfo(
        current_streak=streak.current_streak if streak else 0,
        longest_streak=streak.longest_streak if streak else 0,
        total_save_days=streak.total_save_days if streak else 0,
    )

    # Future value estimate
    age = estimate_age_from_persona(user.persona or "student")
    monthly_rate = total_saved / max(1, (streak_info.total_save_days / 30))
    future_val = estimate_future_value(
        current_savings=vault_balance + total_saved,
        monthly_save_rate=monthly_rate,
        current_age=age,
    )

    # Mini leaderboard (top 3 + current user)
    cycle = get_current_cycle_number()
    lb_result = await db.execute(
        select(LeaderboardEntry, User)
        .join(User, LeaderboardEntry.user_id == User.id)
        .where(LeaderboardEntry.league == user.league)
        .where(LeaderboardEntry.cycle_number == cycle)
        .order_by(LeaderboardEntry.rank)
        .limit(3)
    )
    top_3 = [
        MiniLeaderboardEntry(
            rank=e.rank,
            display_name=u.display_name,
            composite_score=float(e.composite_score),
            is_current_user=(u.id == user.id),
        )
        for e, u in lb_result.all()
    ]

    # Add current user if not in top 3
    if not any(e.is_current_user for e in top_3):
        my_lb = await db.execute(
            select(LeaderboardEntry)
            .where(LeaderboardEntry.user_id == user.id, LeaderboardEntry.cycle_number == cycle)
        )
        my_entry = my_lb.scalar_one_or_none()
        if my_entry:
            top_3.append(MiniLeaderboardEntry(
                rank=my_entry.rank,
                display_name=user.display_name,
                composite_score=float(my_entry.composite_score),
                is_current_user=True,
            ))

    # Portfolio
    portfolio = await get_portfolio(db, user.id)

    # Recent score events
    events_result = await db.execute(
        select(ScoreHistory)
        .where(ScoreHistory.user_id == user.id)
        .order_by(ScoreHistory.created_at.desc())
        .limit(5)
    )
    recent_events = [
        {
            "event": e.event,
            "delta": e.delta,
            "drip_score": e.drip_score,
            "tier": e.tier,
            "created_at": e.created_at.isoformat(),
        }
        for e in events_result.scalars().all()
    ]

    return DashboardResponse(
        display_name=user.display_name,
        league=user.league,
        tier=user.tier,
        drip_score=user.drip_score,
        vault_balance=vault_balance,
        total_saved_lifetime=total_saved,
        save_count_current_cycle=save_count,
        streak=streak_info,
        villain_arc=user.villain_arc,
        redemption_active=user.redemption_active,
        future_value_estimate=future_val,
        leaderboard_preview=top_3,
        total_invested=portfolio.total_invested,
        portfolio_current_value=portfolio.total_current_value,
        portfolio_returns_pct=portfolio.total_returns_pct,
        recent_events=recent_events,
    )
