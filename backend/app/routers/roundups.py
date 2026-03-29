"""Roundups router — simulated round-up from spending."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.vault import RoundupRequest, RoundupResponse
from app.services.vault_service import roundup_save

router = APIRouter(prefix="/roundups", tags=["roundups"])


@router.post("", response_model=RoundupResponse)
async def simulate_roundup(
    body: RoundupRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Simulate a round-up from spending.
    Example: spend ₹47 → rounded to ₹50 → ₹3 goes to vault.
    """
    if body.spend_amount <= 0:
        raise HTTPException(status_code=400, detail="Spend amount must be positive")

    try:
        result = await roundup_save(db, user, body.spend_amount)
        return RoundupResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
