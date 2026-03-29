"""Onboarding router — one-time onboarding flow."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import OnboardingSubmit, UserProfile, OnboardingStatus
from app.services.user_service import complete_onboarding

router = APIRouter(prefix="/onboarding", tags=["onboarding"])


@router.post("/complete", response_model=UserProfile)
async def submit_onboarding(
    body: OnboardingSubmit,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit onboarding answers — assigns league. Can only be done once."""
    if user.onboarding_complete:
        raise HTTPException(status_code=400, detail="Onboarding already completed")

    valid_personas = {"student", "intern", "early_jobber", "mid_level"}
    if body.persona not in valid_personas:
        raise HTTPException(status_code=400, detail=f"Persona must be one of: {valid_personas}")

    if body.monthly_income < 0:
        raise HTTPException(status_code=400, detail="Monthly income must be non-negative")

    user = await complete_onboarding(db, user, body)
    return user


@router.get("/status", response_model=OnboardingStatus)
async def onboarding_status(user: User = Depends(get_current_user)):
    """Check if onboarding is complete."""
    return OnboardingStatus(
        onboarding_complete=user.onboarding_complete,
        league=user.league,
    )
