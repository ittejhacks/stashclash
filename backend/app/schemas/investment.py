"""Investment and Fund schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class FundOut(BaseModel):
    id: UUID
    name: str
    category: str
    risk_level: str
    simulated_nav: float
    simulated_1y_return: float
    simulated_3y_return: float
    description: str

    model_config = {"from_attributes": True}


class InvestRequest(BaseModel):
    fund_id: UUID
    amount: float
    type: str = "manual"  # manual | auto_sweep


class RedeemRequest(BaseModel):
    investment_id: UUID


class InvestmentOut(BaseModel):
    id: UUID
    fund_id: UUID
    fund_name: str | None = None
    amount: float
    units: float
    type: str
    status: str
    current_value: float
    created_at: datetime
    executed_at: datetime | None

    model_config = {"from_attributes": True}


class PortfolioOut(BaseModel):
    total_invested: float
    total_current_value: float
    total_returns: float
    total_returns_pct: float
    investments: list[InvestmentOut]
