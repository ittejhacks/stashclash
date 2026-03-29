"""Streak engine — daily streak tracking, breaks, villain arc, and redemption."""

from datetime import date, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.leaderboard import Streak
from app.config import get_settings


async def update_streak_on_save(streak: Streak, today: date | None = None) -> dict:
    """
    Update streak when user saves. Returns info about what changed.
    """
    today = today or date.today()
    result = {"streak_incremented": False, "redemption_progress": False}

    if streak.last_save_date is None:
        # First ever save
        streak.current_streak = 1
        streak.longest_streak = 1
        streak.total_save_days = 1
        streak.last_save_date = today
        streak.broken_today = False
        result["streak_incremented"] = True
        return result

    days_diff = (today - streak.last_save_date).days

    if days_diff == 0:
        # Already saved today — no streak change
        return result
    elif days_diff == 1:
        # Consecutive day — increment streak
        streak.current_streak += 1
        streak.total_save_days += 1
        streak.broken_today = False
        result["streak_incremented"] = True
    elif days_diff > 1:
        # Missed days — streak breaks
        streak.current_streak = 1
        streak.total_save_days += 1
        streak.broken_today = True
        result["streak_incremented"] = True

    streak.last_save_date = today
    streak.longest_streak = max(streak.longest_streak, streak.current_streak)

    return result


def break_streak(streak: Streak) -> int:
    """
    Force-break a streak (e.g., on withdrawal). Returns penalty points.
    """
    settings = get_settings()
    penalty = 0

    if streak.current_streak > 0:
        streak.current_streak = 0
        streak.broken_today = True
        penalty = settings.streak_break_penalty

    return penalty


def check_redemption_eligibility(streak: Streak) -> bool:
    """Check if user has saved for 7 consecutive days after villain arc."""
    settings = get_settings()
    return streak.current_streak >= settings.redemption_days_required


def get_consistency_score(current_streak: int, max_days: int = 30) -> float:
    """
    Consistency score component: min(streak / 30, 1.0) × 100.
    30-day streak = max score of 100.
    """
    return min(current_streak / max_days, 1.0) * 100
