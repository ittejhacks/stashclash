"""Leaderboard service — per-league ranking with 60-day cycles."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.vault import VaultSummary
from app.models.leaderboard import LeaderboardEntry, Streak
from app.engine.scoring import compute_composite_leaderboard_score, compute_early_mover_bonus
from app.engine.fairness import get_league_percentiles, normalize_savings
from app.engine.streak import get_consistency_score
from app.config import get_settings


def get_current_cycle_number() -> int:
    """Calculate cycle number based on a fixed epoch (Jan 1 2025)."""
    epoch = datetime(2025, 1, 1, tzinfo=timezone.utc)
    now = datetime.now(timezone.utc)
    settings = get_settings()
    days_since = (now - epoch).days
    return days_since // settings.leaderboard_cycle_days + 1


def get_cycle_dates(cycle_number: int) -> tuple[datetime, datetime]:
    """Get start and end dates for a cycle number."""
    settings = get_settings()
    epoch = datetime(2025, 1, 1, tzinfo=timezone.utc)
    start = epoch + timedelta(days=(cycle_number - 1) * settings.leaderboard_cycle_days)
    end = start + timedelta(days=settings.leaderboard_cycle_days)
    return start, end


async def get_league_leaderboard(
    db: AsyncSession,
    league: str,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """Get ranked leaderboard for a league in the current cycle."""
    cycle = get_current_cycle_number()
    cycle_start, cycle_end = get_cycle_dates(cycle)

    result = await db.execute(
        select(LeaderboardEntry, User)
        .join(User, LeaderboardEntry.user_id == User.id)
        .where(LeaderboardEntry.league == league)
        .where(LeaderboardEntry.cycle_number == cycle)
        .order_by(desc(LeaderboardEntry.composite_score))
        .limit(limit)
        .offset(offset)
    )
    rows = result.all()

    count_result = await db.execute(
        select(func.count())
        .select_from(LeaderboardEntry)
        .where(LeaderboardEntry.league == league)
        .where(LeaderboardEntry.cycle_number == cycle)
    )
    total = count_result.scalar() or 0

    entries = []
    for entry, user in rows:
        entries.append({
            "user_id": user.id,
            "display_name": user.display_name,
            "avatar_url": user.avatar_url,
            "league": entry.league,
            "tier": user.tier,
            "raw_savings": float(entry.raw_savings),
            "normalized_score": float(entry.normalized_score),
            "consistency_score": float(entry.consistency_score),
            "early_mover_score": float(entry.early_mover_score),
            "composite_score": float(entry.composite_score),
            "rank": entry.rank,
        })

    return {
        "league": league,
        "cycle_number": cycle,
        "cycle_start": cycle_start,
        "cycle_end": cycle_end,
        "entries": entries,
        "total_participants": total,
    }


async def get_my_rank(db: AsyncSession, user: User) -> dict:
    """Get current user's rank and neighbors (2 above, 2 below)."""
    cycle = get_current_cycle_number()

    # Get user's entry
    result = await db.execute(
        select(LeaderboardEntry)
        .where(LeaderboardEntry.user_id == user.id)
        .where(LeaderboardEntry.cycle_number == cycle)
    )
    my_entry = result.scalar_one_or_none()

    if not my_entry:
        return {
            "rank": 0,
            "composite_score": 0,
            "league": user.league or "pocket",
            "total_in_league": 0,
            "neighbors": [],
        }

    # Get neighbors
    my_rank = my_entry.rank
    result = await db.execute(
        select(LeaderboardEntry, User)
        .join(User, LeaderboardEntry.user_id == User.id)
        .where(LeaderboardEntry.league == user.league)
        .where(LeaderboardEntry.cycle_number == cycle)
        .where(LeaderboardEntry.rank.between(max(1, my_rank - 2), my_rank + 2))
        .order_by(LeaderboardEntry.rank)
    )
    neighbors = []
    for entry, u in result.all():
        neighbors.append({
            "user_id": u.id,
            "display_name": u.display_name,
            "avatar_url": u.avatar_url,
            "league": entry.league,
            "tier": u.tier,
            "raw_savings": float(entry.raw_savings),
            "normalized_score": float(entry.normalized_score),
            "consistency_score": float(entry.consistency_score),
            "early_mover_score": float(entry.early_mover_score),
            "composite_score": float(entry.composite_score),
            "rank": entry.rank,
            "is_current_user": u.id == user.id,
        })

    count_result = await db.execute(
        select(func.count())
        .select_from(LeaderboardEntry)
        .where(LeaderboardEntry.league == user.league)
        .where(LeaderboardEntry.cycle_number == cycle)
    )
    total = count_result.scalar() or 0

    return {
        "rank": my_entry.rank,
        "composite_score": float(my_entry.composite_score),
        "league": user.league,
        "total_in_league": total,
        "neighbors": neighbors,
    }


async def recalculate_leaderboard(db: AsyncSession, league: str | None = None):
    """
    Recalculate rankings for all users in a league (or all leagues).
    Called by scheduler and admin endpoints.
    """
    cycle = get_current_cycle_number()
    cycle_start, cycle_end = get_cycle_dates(cycle)

    leagues = [league] if league else ["pocket", "grind", "hustle", "builder"]

    for lg in leagues:
        # Get all users in this league
        users_result = await db.execute(
            select(User).where(User.league == lg, User.onboarding_complete == True)
        )
        users = users_result.scalars().all()

        if not users:
            continue

        # Gather data for each user
        entries_data = []
        for user in users:
            vault_result = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user.id))
            vault = vault_result.scalar_one_or_none()
            raw_savings = float(vault.total_saved_lifetime) if vault else 0.0

            streak_result = await db.execute(select(Streak).where(Streak.user_id == user.id))
            streak = streak_result.scalar_one_or_none()
            current_streak = streak.current_streak if streak else 0

            entries_data.append({
                "user": user,
                "raw_savings": raw_savings,
                "current_streak": current_streak,
            })

        # Compute percentiles for normalization
        savings_values = sorted([e["raw_savings"] for e in entries_data])
        if len(savings_values) >= 3:
            p5 = savings_values[max(0, int(len(savings_values) * 0.05))]
            p95 = savings_values[min(len(savings_values) - 1, int(len(savings_values) * 0.95))]
        else:
            p5 = 0.0
            p95 = max(savings_values) if savings_values else 1000.0
        if p95 <= p5:
            p95 = p5 + 1000

        # Compute scores
        scored = []
        for ed in entries_data:
            norm = normalize_savings(ed["raw_savings"], p5, p95)
            consistency = get_consistency_score(ed["current_streak"])
            early_mover = compute_early_mover_bonus(cycle_start)
            composite = compute_composite_leaderboard_score(norm, consistency, early_mover)

            scored.append({
                **ed,
                "normalized_score": norm,
                "consistency_score": consistency,
                "early_mover_score": early_mover,
                "composite_score": composite,
            })

        # Sort by composite score descending
        scored.sort(key=lambda x: x["composite_score"], reverse=True)

        # Upsert leaderboard entries
        for rank, entry in enumerate(scored, 1):
            result = await db.execute(
                select(LeaderboardEntry)
                .where(LeaderboardEntry.user_id == entry["user"].id)
                .where(LeaderboardEntry.cycle_number == cycle)
            )
            lb_entry = result.scalar_one_or_none()

            if lb_entry:
                lb_entry.raw_savings = entry["raw_savings"]
                lb_entry.normalized_score = entry["normalized_score"]
                lb_entry.consistency_score = entry["consistency_score"]
                lb_entry.early_mover_score = entry["early_mover_score"]
                lb_entry.composite_score = entry["composite_score"]
                lb_entry.rank = rank
            else:
                lb_entry = LeaderboardEntry(
                    user_id=entry["user"].id,
                    league=lg,
                    cycle_number=cycle,
                    raw_savings=entry["raw_savings"],
                    normalized_score=entry["normalized_score"],
                    consistency_score=entry["consistency_score"],
                    early_mover_score=entry["early_mover_score"],
                    composite_score=entry["composite_score"],
                    rank=rank,
                    cycle_start=cycle_start,
                    cycle_end=cycle_end,
                )
                db.add(lb_entry)

    await db.flush()
