"""Pytest configuration and fixtures."""

import pytest


@pytest.fixture
def settings():
    """Override settings for testing."""
    from app.config import Settings
    return Settings(
        database_url="sqlite+aiosqlite:///test.db",
        supabase_jwt_secret="test-secret-key-for-testing-only",
        gemini_api_key="",
        environment="testing",
    )
