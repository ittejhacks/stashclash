"""Tests for scoring engine."""

import pytest
from datetime import datetime, timezone, timedelta

from app.engine.scoring import compute_drip_score, compute_early_mover_bonus, compute_composite_leaderboard_score
from app.engine.fairness import normalize_savings
from app.engine.streak import get_consistency_score
from app.engine.tier import get_tier, check_tier_change
from app.engine.future_value import estimate_future_value


class TestDripScore:
    def test_all_zeros(self):
        score = compute_drip_score(0, 0, 0)
        assert score == 0

    def test_all_max(self):
        score = compute_drip_score(100, 100, 100)
        assert score == 100

    def test_weighted_calculation(self):
        # savings=50*0.4 + streak=50*0.4 + early=50*0.2 = 20+20+10 = 50
        score = compute_drip_score(50, 50, 50)
        assert score == 50

    def test_savings_heavy(self):
        # savings=100*0.4 + streak=0*0.4 + early=0*0.2 = 40
        score = compute_drip_score(100, 0, 0)
        assert score == 40

    def test_clamped_to_100(self):
        score = compute_drip_score(150, 150, 150)
        assert score == 100


class TestEarlyMoverBonus:
    def test_day_zero(self):
        now = datetime.now(timezone.utc)
        bonus = compute_early_mover_bonus(now, now)
        assert bonus == 100.0

    def test_day_7(self):
        start = datetime.now(timezone.utc) - timedelta(days=7)
        bonus = compute_early_mover_bonus(start)
        assert bonus == 50.0

    def test_day_14_plus(self):
        start = datetime.now(timezone.utc) - timedelta(days=20)
        bonus = compute_early_mover_bonus(start)
        assert bonus == 0.0


class TestNormalization:
    def test_at_p5(self):
        assert normalize_savings(100, 100, 1000) == 0.0

    def test_at_p95(self):
        assert normalize_savings(1000, 100, 1000) == 100.0

    def test_midpoint(self):
        result = normalize_savings(550, 100, 1000)
        assert result == 50.0

    def test_above_p95(self):
        result = normalize_savings(2000, 100, 1000)
        assert result == 100.0  # capped

    def test_below_p5(self):
        result = normalize_savings(0, 100, 1000)
        assert result == 0.0  # floored


class TestConsistencyScore:
    def test_zero_streak(self):
        assert get_consistency_score(0) == 0.0

    def test_max_streak(self):
        assert get_consistency_score(30) == 100.0

    def test_half_streak(self):
        assert get_consistency_score(15) == 50.0

    def test_over_max(self):
        assert get_consistency_score(60) == 100.0  # capped at 1.0


class TestTier:
    def test_all_tiers(self):
        assert get_tier(0) == "broke_era"
        assert get_tier(20) == "broke_era"
        assert get_tier(21) == "grinding"
        assert get_tier(40) == "grinding"
        assert get_tier(50) == "building_different"
        assert get_tier(70) == "quietly_wealthy"
        assert get_tier(90) == "legacy_mode"
        assert get_tier(100) == "legacy_mode"

    def test_tier_change(self):
        changed, old, new = check_tier_change(20, 21)
        assert changed is True
        assert old == "broke_era"
        assert new == "grinding"

    def test_no_tier_change(self):
        changed, old, new = check_tier_change(25, 30)
        assert changed is False


class TestFutureValue:
    def test_basic_growth(self):
        fv = estimate_future_value(1000, 500, 22, 60, 0.12)
        assert fv > 1000  # should grow significantly

    def test_zero_savings(self):
        fv = estimate_future_value(0, 0, 22, 60, 0.12)
        assert fv == 0.0

    def test_lump_sum_only(self):
        fv = estimate_future_value(10000, 0, 22, 60, 0.12)
        assert fv > 10000
