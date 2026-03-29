"""Funds router — mutual fund catalog."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.investment import FundOut
from app.services.invest_service import list_funds

router = APIRouter(prefix="/funds", tags=["funds"])


@router.get("", response_model=list[FundOut])
async def get_funds(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all available mutual funds."""
    funds = await list_funds(db)
    return funds
