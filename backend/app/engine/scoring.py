"""Scoring engine — computes Drip Score from normalized savings, streak, and early mover bonus."""

from datetime import datetime, timezone

from app.config import get_settings
from app.engine.fairness import normalize_savings
from app.engine.streak import get_consistency_score


def compute_early_mover_bonus(cycle_start: datetime, save_time: datetime | None = None) -> float:
    """
    Early mover bonus: saves in the first 14 days of a cycle score higher.
    Formula: max(0, 1 - (days_since_start / 14)) × 100
    """
    save_time = save_time or datetime.now(timezone.utc)

    # Handle timezone-naive datetimes
    if cycle_start.tzinfo is None:
        cycle_start = cycle_start.replace(tzinfo=timezone.utc)
    if save_time.tzinfo is None:
        save_time = save_time.replace(tzinfo=timezone.utc)

    days_since_start = (save_time - cycle_start).days
    bonus = max(0.0, 1.0 - (days_since_start / 14.0)) * 100
    return round(bonus, 2)


def compute_drip_score(
    normalized_savings_score: float,
    consistency_score: float,
    early_mover_score: float,
) -> int:
    """
    Drip Score = savings×0.40 + streak×0.40 + early_mover×0.20
    Result is clamped to 0-100 integer.
    """
    settings = get_settings()

    raw = (
        normalized_savings_score * settings.savings_weight
        + consistency_score * settings.streak_weight
        + early_mover_score * settings.early_mover_weight
    )
    return max(0, min(100, round(raw)))


def compute_composite_leaderboard_score(
    normalized_savings_score: float,
    consistency_score: float,
    early_mover_score: float,
) -> float:
    """Same formula as drip score but returns float for ranking precision."""
    settings = get_settings()
    raw = (
        normalized_savings_score * settings.savings_weight
        + consistency_score * settings.streak_weight
        + early_mover_score * settings.early_mover_weight
    )
    return round(max(0.0, min(100.0, raw)), 2)
