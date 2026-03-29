"""User request/response schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: str
    display_name: str
    supabase_uid: str


class OnboardingSubmit(BaseModel):
    persona: str  # student | intern | early_jobber | mid_level
    monthly_income: int
    income_source: str  # allowance | freelance | salary | stipend | other


class UserProfile(BaseModel):
    id: UUID
    email: str
    display_name: str
    avatar_url: str | None
    persona: str | None
    monthly_income: int | None
    income_source: str | None
    league: str | None
    drip_score: int
    tier: str
    onboarding_complete: bool
    villain_arc: bool
    redemption_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class OnboardingStatus(BaseModel):
    onboarding_complete: bool
    league: str | None
