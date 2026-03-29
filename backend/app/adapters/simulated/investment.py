"""Simulated investment adapter — instant order execution with mock reference IDs."""

import uuid as uuid_mod
from uuid import UUID

from app.adapters.base import InvestmentAdapter


class SimulatedInvestmentAdapter(InvestmentAdapter):

    async def execute_order(self, user_id: UUID, fund_id: UUID, amount: float, nav: float) -> dict:
        """Simulate a mutual fund purchase. Units = amount / NAV."""
        if nav <= 0:
            raise ValueError("NAV must be positive")

        units = round(amount / nav, 6)
        return {
            "units": units,
            "nav": nav,
            "reference": f"SIM-BUY-{uuid_mod.uuid4().hex[:12].upper()}",
        }

    async def redeem_order(self, user_id: UUID, investment_id: UUID, units: float, nav: float) -> dict:
        """Simulate a redemption. Amount = units × NAV."""
        amount = round(units * nav, 2)
        return {
            "amount": amount,
            "reference": f"SIM-SELL-{uuid_mod.uuid4().hex[:12].upper()}",
        }
