"""Simulated round-up adapter — calculates round-up to nearest ₹10."""

import math

from app.adapters.base import RoundupAdapter


class SimulatedRoundupAdapter(RoundupAdapter):

    def calculate_roundup(self, spend_amount: float) -> tuple[float, float]:
        """
        Round up to next multiple of 10.
        Example: spend ₹47 → rounded to ₹50 → roundup = ₹3
        Minimum roundup is ₹1 (if already a multiple of 10, round up to next 10).
        """
        if spend_amount <= 0:
            raise ValueError("Spend amount must be positive")

        rounded_to = math.ceil(spend_amount / 10) * 10
        if rounded_to == spend_amount:
            rounded_to += 10  # exact multiples still generate a roundup

        roundup_amount = round(rounded_to - spend_amount, 2)
        return rounded_to, roundup_amount
