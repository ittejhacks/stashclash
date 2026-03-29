"""Leaderboard schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class LeaderboardEntryOut(BaseModel):
    user_id: UUID
    display_name: str
    avatar_url: str | None
    league: str
    tier: str
    raw_savings: float
    normalized_score: float
    consistency_score: float
    early_mover_score: float
    composite_score: float
    rank: int

    model_config = {"from_attributes": True}


class LeaderboardResponse(BaseModel):
    league: str
    cycle_number: int
    cycle_start: datetime
    cycle_end: datetime
    entries: list[LeaderboardEntryOut]
    total_participants: int


class MyRankResponse(BaseModel):
    rank: int
    composite_score: float
    league: str
    total_in_league: int
    neighbors: list[LeaderboardEntryOut]  # 2 above + 2 below
