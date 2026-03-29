"""Profile router — score, tier, and score history."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.scoring_service import get_score_history
from app.engine.tier import get_tier_info

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/profile/score")
async def score_profile(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get detailed score profile — drip score, tier info, villain/redemption status."""
    tier_info = get_tier_info(user.tier)
    return {
        "drip_score": user.drip_score,
        "tier": user.tier,
        "tier_label": tier_info["label"],
        "tier_emoji": tier_info["emoji"],
        "tier_vibe": tier_info["vibe"],
        "villain_arc": user.villain_arc,
        "redemption_active": user.redemption_active,
        "league": user.league,
    }


@router.get("/profile/history")
async def score_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get score change history."""
    history = await get_score_history(db, user.id)
    return [
        {
            "drip_score": h.drip_score,
            "tier": h.tier,
            "event": h.event,
            "delta": h.delta,
            "created_at": h.created_at.isoformat(),
        }
        for h in history
    ]
