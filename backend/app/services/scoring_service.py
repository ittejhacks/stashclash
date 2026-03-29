"""Scoring service — orchestrates Drip Score recalculation and score history."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.vault import VaultSummary
from app.models.leaderboard import Streak, ScoreHistory, LeaderboardEntry
from app.engine.scoring import compute_drip_score, compute_early_mover_bonus
from app.engine.fairness import normalize_savings
from app.engine.streak import get_consistency_score, check_redemption_eligibility
from app.engine.tier import get_tier, check_tier_change
from app.config import get_settings


async def recalculate_user_score(
    db: AsyncSession,
    user: User,
    event: str,
    extra_penalty: int = 0,
) -> int:
    """
    Recalculate a user's Drip Score after an event.
    Returns the new score.
    """
    settings = get_settings()
    old_score = user.drip_score

    # Get vault summary
    vault_result = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user.id))
    vault = vault_result.scalar_one_or_none()
    raw_savings = float(vault.total_saved_lifetime) if vault else 0.0
    cycle_start = vault.cycle_start if vault else datetime.now(timezone.utc)

    # Get streak
    streak_result = await db.execute(select(Streak).where(Streak.user_id == user.id))
    streak = streak_result.scalar_one_or_none()
    current_streak = streak.current_streak if streak else 0

    # Compute components
    # For normalization, use simple league-based scale in MVP
    # (full percentile normalization runs in leaderboard recalc)
    league_scale = {
        "pocket": 2000,
        "grind": 5000,
        "hustle": 15000,
        "builder": 40000,
    }
    scale = league_scale.get(user.league, 5000)
    normalized = min(100.0, (raw_savings / scale) * 100)

    consistency = get_consistency_score(current_streak)
    early_mover = compute_early_mover_bonus(cycle_start)

    new_score = compute_drip_score(normalized, consistency, early_mover)

    # Apply withdrawal penalty
    if event == "withdraw":
        new_score = max(0, new_score - settings.withdrawal_score_penalty - extra_penalty)

    # Check redemption
    if user.villain_arc and streak and check_redemption_eligibility(streak):
        user.villain_arc = False
        user.redemption_active = True
        user.redemption_streak = 0
        new_score = min(100, new_score + settings.redemption_bonus)
        # Log redemption event
        redemption_entry = ScoreHistory(
            user_id=user.id,
            drip_score=new_score,
            tier=get_tier(new_score),
            event="redemption",
            delta=settings.redemption_bonus,
        )
        db.add(redemption_entry)

    # Update user
    delta = new_score - old_score
    user.drip_score = new_score
    user.tier = get_tier(new_score)

    # Log score history
    history_entry = ScoreHistory(
        user_id=user.id,
        drip_score=new_score,
        tier=user.tier,
        event=event,
        delta=delta,
    )
    db.add(history_entry)

    # Check tier transition for notification
    changed, old_tier, new_tier = check_tier_change(old_score, new_score)
    if changed:
        from app.services.notification_service import create_notification
        if new_score > old_score:
            await create_notification(
                db, user.id,
                title="Tier Up! 🚀",
                message=f"You leveled up to {new_tier.replace('_', ' ').title()}!",
                notif_type="tier_up",
            )

    await db.flush()
    return new_score


async def get_score_history(db: AsyncSession, user_id, limit: int = 20) -> list[ScoreHistory]:
    result = await db.execute(
        select(ScoreHistory)
        .where(ScoreHistory.user_id == user_id)
        .order_by(ScoreHistory.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())
