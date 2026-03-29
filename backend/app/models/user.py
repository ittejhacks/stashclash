"""User model — core identity, league, scoring, and gamification state."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    supabase_uid: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Onboarding
    persona: Mapped[str | None] = mapped_column(String(50), nullable=True)
    monthly_income: Mapped[int | None] = mapped_column(Integer, nullable=True)
    income_source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    league: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    onboarding_complete: Mapped[bool] = mapped_column(Boolean, default=False)

    # Gamification state
    drip_score: Mapped[int] = mapped_column(Integer, default=0)
    tier: Mapped[str] = mapped_column(String(50), default="broke_era")
    villain_arc: Mapped[bool] = mapped_column(Boolean, default=False)
    redemption_active: Mapped[bool] = mapped_column(Boolean, default=False)
    redemption_streak: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    vault_transactions: Mapped[list["VaultTransaction"]] = relationship(back_populates="user")
    vault_summary: Mapped["VaultSummary | None"] = relationship(back_populates="user", uselist=False)
    investments: Mapped[list["Investment"]] = relationship(back_populates="user")
    streak: Mapped["Streak | None"] = relationship(back_populates="user", uselist=False)
    leaderboard_entries: Mapped[list["LeaderboardEntry"]] = relationship(back_populates="user")
    score_history: Mapped[list["ScoreHistory"]] = relationship(back_populates="user")
    notifications: Mapped[list["Notification"]] = relationship(back_populates="user")
