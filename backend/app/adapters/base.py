"""Abstract adapter interfaces — swap simulated for production without changing services."""

from abc import ABC, abstractmethod
from uuid import UUID


class RoundupAdapter(ABC):
    """Calculates round-up amounts from spend transactions."""

    @abstractmethod
    def calculate_roundup(self, spend_amount: float) -> tuple[float, float]:
        """Returns (rounded_to, roundup_amount)."""
        ...


class PaymentAdapter(ABC):
    """Handles payment settlement (vault funding, withdrawals)."""

    @abstractmethod
    async def credit(self, user_id: UUID, amount: float) -> str:
        """Credit amount. Returns transaction reference."""
        ...

    @abstractmethod
    async def debit(self, user_id: UUID, amount: float) -> str:
        """Debit amount. Returns transaction reference."""
        ...


class InvestmentAdapter(ABC):
    """Handles mutual fund order execution."""

    @abstractmethod
    async def execute_order(self, user_id: UUID, fund_id: UUID, amount: float, nav: float) -> dict:
        """Execute a buy order. Returns {units, nav, reference}."""
        ...

    @abstractmethod
    async def redeem_order(self, user_id: UUID, investment_id: UUID, units: float, nav: float) -> dict:
        """Redeem units. Returns {amount, reference}."""
        ...
