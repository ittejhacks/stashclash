"""Dashboard aggregate schema — single endpoint to power the home screen."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class StreakInfo(BaseModel):
    current_streak: int
    longest_streak: int
    total_save_days: int


class MiniLeaderboardEntry(BaseModel):
    rank: int
    display_name: str
    composite_score: float
    is_current_user: bool = False


class DashboardResponse(BaseModel):
    # Identity
    display_name: str
    league: str | None
    tier: str
    drip_score: int

    # Vault
    vault_balance: float
    total_saved_lifetime: float
    save_count_current_cycle: int

    # Streak
    streak: StreakInfo

    # Gamification
    villain_arc: bool
    redemption_active: bool
    future_value_estimate: float

    # Mini leaderboard (top 3 + current user)
    leaderboard_preview: list[MiniLeaderboardEntry]

    # Portfolio quick stats
    total_invested: float
    portfolio_current_value: float
    portfolio_returns_pct: float

    # Recent score events
    recent_events: list[dict]
