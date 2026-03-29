"""Application settings loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ── App ───────────────────────────────────────────
    app_name: str = "StashClash API"
    environment: str = "development"
    debug: bool = True

    # ── Database ──────────────────────────────────────
    # MUST use postgresql+asyncpg:// for async engine
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/stashclash"

    # ── Supabase ──────────────────────────────────────
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_jwt_secret: str = ""

    # ── Gemini AI ─────────────────────────────────────
    gemini_api_key: str = ""

    # ── Scoring Weights ───────────────────────────────
    savings_weight: float = 0.40
    streak_weight: float = 0.40
    early_mover_weight: float = 0.20

    # ── Cycle Durations ───────────────────────────────
    vault_sweep_days: int = 28
    leaderboard_cycle_days: int = 60

    # ── Withdrawal Penalties ──────────────────────────
    withdrawal_score_penalty: int = 15
    streak_break_penalty: int = 10
    redemption_bonus: int = 10
    redemption_days_required: int = 7

    # ── Future Value Defaults ─────────────────────────
    default_annual_return: float = 0.12
    default_retirement_age: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()