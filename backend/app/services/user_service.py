"""User service — registration, profile, onboarding."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.vault import VaultSummary
from app.models.leaderboard import Streak
from app.engine.league import assign_league
from app.schemas.user import UserCreate, OnboardingSubmit


async def get_or_create_user(db: AsyncSession, supabase_uid: str, email: str, display_name: str) -> User:
    """Find existing user by Supabase UID or create a new one."""
    result = await db.execute(select(User).where(User.supabase_uid == supabase_uid))
    user = result.scalar_one_or_none()

    if user:
        return user

    user = User(
        supabase_uid=supabase_uid,
        email=email,
        display_name=display_name,
    )
    db.add(user)
    await db.flush()

    # Initialize vault summary and streak
    vault_summary = VaultSummary(user_id=user.id)
    streak = Streak(user_id=user.id)
    db.add(vault_summary)
    db.add(streak)
    await db.flush()

    return user


async def get_user_by_supabase_uid(db: AsyncSession, supabase_uid: str) -> User | None:
    result = await db.execute(select(User).where(User.supabase_uid == supabase_uid))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: UUID) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def complete_onboarding(db: AsyncSession, user: User, data: OnboardingSubmit) -> User:
    """Submit onboarding answers and assign league."""
    if user.onboarding_complete:
        return user

    user.persona = data.persona
    user.monthly_income = data.monthly_income
    user.income_source = data.income_source
    user.league = assign_league(data.persona, data.monthly_income)
    user.onboarding_complete = True

    await db.flush()
    return user
