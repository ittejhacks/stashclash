"""Leaderboard router — per-league rankings."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.leaderboard_service import get_league_leaderboard, get_my_rank

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("/me")
async def my_rank(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's rank and neighboring entries."""
    return await get_my_rank(db, user)


@router.get("/{league}")
async def league_leaderboard(
    league: str,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get leaderboard for a specific league."""
    valid = {"pocket", "grind", "hustle", "builder"}
    if league not in valid:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=f"League must be one of: {valid}")

    return await get_league_leaderboard(db, league, limit, offset)
