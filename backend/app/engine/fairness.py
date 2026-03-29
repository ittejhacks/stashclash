"""Fairness engine — league-scoped percentile normalization."""

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.leaderboard import LeaderboardEntry


async def get_league_percentiles(db: AsyncSession, league: str, cycle_number: int) -> tuple[float, float]:
    """
    Compute 5th and 95th percentile of raw_savings for a league in a cycle.
    Returns (p5, p95). Falls back to (0, 1000) if insufficient data.
    """
    result = await db.execute(
        select(LeaderboardEntry.raw_savings)
        .where(LeaderboardEntry.league == league)
        .where(LeaderboardEntry.cycle_number == cycle_number)
        .order_by(LeaderboardEntry.raw_savings)
    )
    values = [float(row[0]) for row in result.all()]

    if len(values) < 3:
        return 0.0, 1000.0

    p5_idx = max(0, int(len(values) * 0.05))
    p95_idx = min(len(values) - 1, int(len(values) * 0.95))

    p5 = values[p5_idx]
    p95 = values[p95_idx]

    if p95 <= p5:
        p95 = p5 + 1000  # prevent division by zero

    return p5, p95


def normalize_savings(raw_savings: float, league_p5: float, league_p95: float) -> float:
    """
    Normalize a user's savings within their league's range to 0-100.
    Capped at 100.
    """
    if league_p95 <= league_p5:
        return 50.0  # insufficient data fallback

    normalized = ((raw_savings - league_p5) / (league_p95 - league_p5)) * 100
    return max(0.0, min(100.0, round(normalized, 2)))
