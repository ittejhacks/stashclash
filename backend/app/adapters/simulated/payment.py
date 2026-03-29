"""Simulated payment adapter — instant credit/debit with mock settlement."""

import uuid as uuid_mod
from uuid import UUID

from app.adapters.base import PaymentAdapter


class SimulatedPaymentAdapter(PaymentAdapter):

    async def credit(self, user_id: UUID, amount: float) -> str:
        """Simulate crediting user vault. Returns mock transaction reference."""
        return f"SIM-CR-{uuid_mod.uuid4().hex[:12].upper()}"

    async def debit(self, user_id: UUID, amount: float) -> str:
        """Simulate debiting user vault. Returns mock transaction reference."""
        return f"SIM-DR-{uuid_mod.uuid4().hex[:12].upper()}"
