"""AI recommendation engine — Gemini-powered with static fallback."""

import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.gemini_client import generate_recommendation
from app.ai.prompts import build_recommendation_prompt
from app.models.investment import Fund, Investment
from app.models.user import User
from app.models.vault import VaultSummary
from app.schemas.ai import FundRecommendation, AIRecommendationResponse

logger = logging.getLogger(__name__)


async def get_ai_recommendation(user: User, db: AsyncSession) -> AIRecommendationResponse:
    """
    Get fund recommendations — tries Gemini first, falls back to static picks.
    """
    # Gather context
    vault = await db.execute(select(VaultSummary).where(VaultSummary.user_id == user.id))
    vault_summary = vault.scalar_one_or_none()
    vault_balance = float(vault_summary.total_balance) if vault_summary else 0.0

    # Get available funds
    funds_result = await db.execute(select(Fund).where(Fund.is_active == True))
    funds = funds_result.scalars().all()

    if not funds:
        return AIRecommendationResponse(
            recommendations=[],
            source="fallback",
            disclaimer="No funds available. This is simulated. Not real financial advice.",
        )

    # Get portfolio summary
    investments_result = await db.execute(
        select(Investment).where(Investment.user_id == user.id, Investment.status == "executed")
    )
    investments = investments_result.scalars().all()
    portfolio_summary = "No existing investments" if not investments else ", ".join(
        f"₹{float(inv.current_value):,.0f} in fund" for inv in investments[:5]
    )

    # Build fund list for prompt
    fund_list = "\n".join(
        f"- {f.id} | {f.name} | {f.category} | {f.risk_level} | NAV: ₹{float(f.simulated_nav):.2f} | 1Y: {float(f.simulated_1y_return)}%"
        for f in funds
    )

    # Try Gemini
    prompt = build_recommendation_prompt(
        league=user.league or "pocket",
        monthly_income=user.monthly_income or 5000,
        vault_balance=vault_balance,
        portfolio_summary=portfolio_summary,
        fund_list=fund_list,
    )

    gemini_result = await generate_recommendation(prompt)

    if gemini_result and "recommendations" in gemini_result:
        # Validate fund IDs exist
        fund_ids = {str(f.id) for f in funds}
        fund_names = {str(f.id): f.name for f in funds}
        valid_recs = []

        for rec in gemini_result["recommendations"]:
            fid = rec.get("fund_id", "")
            if fid in fund_ids:
                valid_recs.append(FundRecommendation(
                    fund_id=UUID(fid),
                    fund_name=fund_names[fid],
                    allocation_pct=rec.get("allocation_pct", 33),
                    reason=rec.get("reason", "solid pick for your profile"),
                ))

        if valid_recs:
            return AIRecommendationResponse(recommendations=valid_recs, source="gemini")

    # Fallback — static recommendation based on league
    return _get_fallback_recommendation(funds, user.league or "pocket")


def _get_fallback_recommendation(funds: list[Fund], league: str) -> AIRecommendationResponse:
    """Static fallback when Gemini is unavailable."""
    risk_preference = {
        "pocket": ["liquid", "debt"],
        "grind": ["debt", "hybrid"],
        "hustle": ["hybrid", "equity"],
        "builder": ["equity", "hybrid"],
    }
    preferred_categories = risk_preference.get(league, ["hybrid"])

    # Pick up to 3 funds matching preference
    selected = []
    for cat in preferred_categories:
        for fund in funds:
            if fund.category == cat and fund not in selected:
                selected.append(fund)
                if len(selected) >= 3:
                    break
        if len(selected) >= 3:
            break

    # Fill remaining with any active fund
    for fund in funds:
        if fund not in selected:
            selected.append(fund)
            if len(selected) >= 3:
                break

    if not selected:
        return AIRecommendationResponse(recommendations=[], source="fallback")

    reasons = [
        "safe play, your vault will thank you 🙏",
        "steady growth, no cap 📈",
        "balanced vibes for the long game 🎯",
    ]

    alloc = round(100 / len(selected), 0)
    recs = [
        FundRecommendation(
            fund_id=f.id,
            fund_name=f.name,
            allocation_pct=alloc,
            reason=reasons[i % len(reasons)],
        )
        for i, f in enumerate(selected)
    ]

    return AIRecommendationResponse(recommendations=recs, source="fallback")
