"""Tests for simulated adapters."""

import pytest
import asyncio

from app.adapters.simulated.roundup import SimulatedRoundupAdapter
from app.adapters.simulated.investment import SimulatedInvestmentAdapter
from app.adapters.simulated.payment import SimulatedPaymentAdapter


class TestRoundupAdapter:
    def setup_method(self):
        self.adapter = SimulatedRoundupAdapter()

    def test_basic_roundup(self):
        rounded_to, roundup = self.adapter.calculate_roundup(47)
        assert rounded_to == 50
        assert roundup == 3

    def test_exact_multiple(self):
        """Exact multiples of 10 should still generate a roundup."""
        rounded_to, roundup = self.adapter.calculate_roundup(40)
        assert rounded_to == 50
        assert roundup == 10

    def test_just_above_multiple(self):
        rounded_to, roundup = self.adapter.calculate_roundup(41)
        assert rounded_to == 50
        assert roundup == 9

    def test_just_below_multiple(self):
        rounded_to, roundup = self.adapter.calculate_roundup(49)
        assert rounded_to == 50
        assert roundup == 1

    def test_small_amount(self):
        rounded_to, roundup = self.adapter.calculate_roundup(4)
        assert rounded_to == 10
        assert roundup == 6

    def test_large_amount(self):
        rounded_to, roundup = self.adapter.calculate_roundup(997)
        assert rounded_to == 1000
        assert roundup == 3

    def test_decimal_amount(self):
        rounded_to, roundup = self.adapter.calculate_roundup(47.50)
        assert rounded_to == 50
        assert roundup == 2.50

    def test_negative_raises(self):
        with pytest.raises(ValueError):
            self.adapter.calculate_roundup(-10)

    def test_zero_raises(self):
        with pytest.raises(ValueError):
            self.adapter.calculate_roundup(0)


class TestInvestmentAdapter:
    def setup_method(self):
        self.adapter = SimulatedInvestmentAdapter()

    @pytest.mark.asyncio
    async def test_execute_order(self):
        from uuid import uuid4
        result = await self.adapter.execute_order(uuid4(), uuid4(), 1000, 45.23)
        assert result["units"] == round(1000 / 45.23, 6)
        assert result["nav"] == 45.23
        assert result["reference"].startswith("SIM-BUY-")

    @pytest.mark.asyncio
    async def test_redeem_order(self):
        from uuid import uuid4
        result = await self.adapter.redeem_order(uuid4(), uuid4(), 22.1, 50.0)
        assert result["amount"] == 1105.0
        assert result["reference"].startswith("SIM-SELL-")

    @pytest.mark.asyncio
    async def test_zero_nav_raises(self):
        from uuid import uuid4
        with pytest.raises(ValueError):
            await self.adapter.execute_order(uuid4(), uuid4(), 1000, 0)


class TestPaymentAdapter:
    def setup_method(self):
        self.adapter = SimulatedPaymentAdapter()

    @pytest.mark.asyncio
    async def test_credit(self):
        from uuid import uuid4
        ref = await self.adapter.credit(uuid4(), 500)
        assert ref.startswith("SIM-CR-")

    @pytest.mark.asyncio
    async def test_debit(self):
        from uuid import uuid4
        ref = await self.adapter.debit(uuid4(), 500)
        assert ref.startswith("SIM-DR-")
