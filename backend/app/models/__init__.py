"""Barrel export — import all models so Alembic and relationships resolve."""

from app.models.base import Base
from app.models.user import User
from app.models.vault import VaultTransaction, VaultSummary
from app.models.investment import Fund, Investment
from app.models.leaderboard import LeaderboardEntry, Streak, ScoreHistory
from app.models.squad import Squad, SquadMember
from app.models.notification import Notification, WrappedSnapshot

__all__ = [
    "Base",
    "User",
    "VaultTransaction",
    "VaultSummary",
    "Fund",
    "Investment",
    "LeaderboardEntry",
    "Streak",
    "ScoreHistory",
    "Squad",
    "SquadMember",
    "Notification",
    "WrappedSnapshot",
]
