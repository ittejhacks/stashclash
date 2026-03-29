"""AI service — thin wrapper around recommendation engine."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.ai.recommendation import get_ai_recommendation
from app.schemas.ai import AIRecommendationResponse


async def get_fund_suggestions(db: AsyncSession, user: User) -> AIRecommendationResponse:
    """Get AI-powered fund recommendations for a user."""
    return await get_ai_recommendation(user, db)
