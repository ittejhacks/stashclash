"""Wrapped router — end-of-cycle summaries."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.wrapped_service import generate_wrapped, get_wrapped_history

router = APIRouter(prefix="/wrapped", tags=["wrapped"])


@router.get("")
async def get_wrapped(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate and return wrapped summary for the current cycle."""
    return await generate_wrapped(db, user)


@router.get("/history")
async def wrapped_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get past wrapped summaries."""
    return await get_wrapped_history(db, user.id)
