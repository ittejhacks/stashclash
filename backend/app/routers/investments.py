"""Investments router — invest, redeem, and portfolio."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.investment import InvestRequest, RedeemRequest, InvestmentOut, PortfolioOut
from app.services.invest_service import invest, redeem_investment, get_portfolio

router = APIRouter(prefix="/investments", tags=["investments"])


@router.post("", response_model=InvestmentOut)
async def create_investment(
    body: InvestRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Place a simulated investment order from vault balance."""
    try:
        inv = await invest(db, user, body.fund_id, body.amount, body.type)
        return InvestmentOut(
            id=inv.id,
            fund_id=inv.fund_id,
            amount=float(inv.amount),
            units=float(inv.units),
            type=inv.type,
            status=inv.status,
            current_value=float(inv.current_value),
            created_at=inv.created_at,
            executed_at=inv.executed_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/redeem")
async def redeem(
    body: RedeemRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Redeem an active investment. Applies score penalty."""
    try:
        return await redeem_investment(db, user, body.investment_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/portfolio", response_model=PortfolioOut)
async def portfolio(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user's investment portfolio summary."""
    return await get_portfolio(db, user.id)
