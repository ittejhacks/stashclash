"""Tests for league assignment engine."""

import pytest

from app.engine.league import assign_league, get_league_info


class TestLeagueAssignment:
    def test_student_always_pocket(self):
        assert assign_league("student", 0) == "pocket"
        assert assign_league("student", 5000) == "pocket"
        assert assign_league("student", 50000) == "pocket"  # student override

    def test_pocket_by_income(self):
        assert assign_league("intern", 3000) == "pocket"
        assert assign_league("early_jobber", 5000) == "pocket"

    def test_grind(self):
        assert assign_league("intern", 8000) == "grind"
        assert assign_league("intern", 15000) == "grind"

    def test_hustle(self):
        assert assign_league("early_jobber", 25000) == "hustle"
        assert assign_league("early_jobber", 40000) == "hustle"

    def test_builder(self):
        assert assign_league("mid_level", 50000) == "builder"
        assert assign_league("mid_level", 100000) == "builder"

    def test_boundary_values(self):
        assert assign_league("intern", 5000) == "pocket"  # <= 5000
        assert assign_league("intern", 5001) == "grind"   # > 5000
        assert assign_league("intern", 15000) == "grind"  # <= 15000
        assert assign_league("intern", 15001) == "hustle"
        assert assign_league("intern", 40000) == "hustle"  # <= 40000
        assert assign_league("intern", 40001) == "builder"


class TestLeagueInfo:
    def test_valid_leagues(self):
        for league in ["pocket", "grind", "hustle", "builder"]:
            info = get_league_info(league)
            assert "label" in info
            assert "emoji" in info

    def test_unknown_fallback(self):
        info = get_league_info("nonexistent")
        assert info == get_league_info("pocket")  # falls back to pocket
