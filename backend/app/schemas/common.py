"""Squad, Notification, and Wrapped schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


# ── Squad ─────────────────────────────────────────────

class SquadCreate(BaseModel):
    name: str


class SquadJoin(BaseModel):
    invite_code: str


class SquadMemberOut(BaseModel):
    user_id: UUID
    display_name: str
    drip_score: int
    tier: str
    role: str
    joined_at: datetime


class SquadOut(BaseModel):
    id: UUID
    name: str
    invite_code: str
    members: list[SquadMemberOut]
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Notification ──────────────────────────────────────

class NotificationOut(BaseModel):
    id: UUID
    title: str
    message: str
    type: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationFeed(BaseModel):
    notifications: list[NotificationOut]
    unread_count: int


# ── Wrapped ───────────────────────────────────────────

class WrappedOut(BaseModel):
    cycle_number: int
    total_saved: float
    total_invested: float
    best_streak: int
    final_rank: int | None
    final_tier: str
    top_fund: str | None
    drip_score: int
    league: str
    highlight: str  # Gen Z copy summary

    model_config = {"from_attributes": True}
