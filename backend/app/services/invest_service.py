"""Investment service — simulated mutual fund ordering and portfolio management."""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.vault import VaultSummary
from app.models.investment import Fund, Investment
from app.adapters.simulated.investment import SimulatedInvestmentAdapter
from app.schemas.investment import PortfolioOut, InvestmentOut

investment_adapter = SimulatedInvestmentAdapter()


async def list_funds(db: AsyncSession) -> list[Fund]:
    result = await db.execute(select(Fund).where(Fund.is_active == True).order_by(Fund.name))
    return list(result.scalars().all())


async def get_fund(db: AsyncSession, fund_id: UUID) -> Fund | None:
    result = await db.execute(select(Fund).where(Fund.id == fund_id))
    return result.scalar_one_or_none()


async def invest(db: AsyncSession, user: User, fund_id: UUID, amount: float, invest_type: str = "manual") -> Investment:
    """Execute a simulated investment order."""
    if amount <= 0:
        raise ValueError("Investment amount must be positive")

    fund = await get_fund(db, fund_id)
    if not fund:
        raise ValueError("Fund not found")

    # Deduct from vault if manual invest
    if invest_type == "manual":
        vault_result = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user.id))
        vault = vault_result.scalar_one_or_none()
        if not vault or float(vault.total_balance) < amount:
            raise ValueError("Insufficient vault balance")
        vault.total_balance = float(vault.total_balance) - amount

    # Execute via adapter
    result = await investment_adapter.execute_order(
        user_id=user.id,
        fund_id=fund_id,
        amount=amount,
        nav=float(fund.simulated_nav),
    )

    # Create investment record
    investment = Investment(
        user_id=user.id,
        fund_id=fund_id,
        amount=amount,
        units=result["units"],
        type=invest_type,
        status="executed",
        current_value=amount,  # initial value = invested amount
        executed_at=datetime.now(timezone.utc),
    )
    db.add(investment)

    # Recalculate score for positive investment behavior
    from app.services.scoring_service import recalculate_user_score
    await recalculate_user_score(db, user, event="invest")

    await db.flush()
    return investment


async def redeem_investment(db: AsyncSession, user: User, investment_id: UUID) -> dict:
    """Redeem an investment — applies withdrawal-like penalty."""
    result = await db.execute(
        select(Investment).where(Investment.id == investment_id, Investment.user_id == user.id)
    )
    investment = result.scalar_one_or_none()
    if not investment:
        raise ValueError("Investment not found")
    if investment.status != "executed":
        raise ValueError("Investment is not active")

    fund = await get_fund(db, investment.fund_id)
    nav = float(fund.simulated_nav) if fund else float(investment.amount / investment.units)

    # Execute redemption
    redeem_result = await investment_adapter.redeem_order(
        user_id=user.id,
        investment_id=investment_id,
        units=float(investment.units),
        nav=nav,
    )

    # Credit back to vault
    vault_result = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user.id))
    vault = vault_result.scalar_one_or_none()
    if vault:
        vault.total_balance = float(vault.total_balance) + redeem_result["amount"]

    investment.status = "redeemed"
    investment.current_value = redeem_result["amount"]

    # Score penalty for redemption (like withdrawal)
    from app.services.scoring_service import recalculate_user_score
    await recalculate_user_score(db, user, event="withdraw")

    await db.flush()
    return {
        "redeemed_amount": redeem_result["amount"],
        "reference": redeem_result["reference"],
    }


async def get_portfolio(db: AsyncSession, user_id: UUID) -> PortfolioOut:
    """Get user's investment portfolio summary."""
    result = await db.execute(
        select(Investment, Fund)
        .join(Fund, Investment.fund_id == Fund.id)
        .where(Investment.user_id == user_id, Investment.status == "executed")
    )
    rows = result.all()

    investments = []
    total_invested = 0.0
    total_current = 0.0

    for inv, fund in rows:
        # Recalculate current value based on latest NAV
        current_val = float(inv.units) * float(fund.simulated_nav)
        investments.append(InvestmentOut(
            id=inv.id,
            fund_id=inv.fund_id,
            fund_name=fund.name,
            amount=float(inv.amount),
            units=float(inv.units),
            type=inv.type,
            status=inv.status,
            current_value=round(current_val, 2),
            created_at=inv.created_at,
            executed_at=inv.executed_at,
        ))
        total_invested += float(inv.amount)
        total_current += current_val

    returns = total_current - total_invested
    returns_pct = (returns / total_invested * 100) if total_invested > 0 else 0.0

    return PortfolioOut(
        total_invested=round(total_invested, 2),
        total_current_value=round(total_current, 2),
        total_returns=round(returns, 2),
        total_returns_pct=round(returns_pct, 2),
        investments=investments,
    )
