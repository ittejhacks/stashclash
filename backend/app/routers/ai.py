"""AI router — Gemini-powered fund recommendations."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.ai import AIRecommendationResponse
from app.services.ai_service import get_fund_suggestions

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/suggest", response_model=AIRecommendationResponse)
async def suggest_funds(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get AI-powered fund recommendations.
    Uses Gemini API if available, falls back to static recommendations.
    """
    return await get_fund_suggestions(db, user)
