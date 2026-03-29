"""Prompt templates for Gemini fund recommendation."""


def build_recommendation_prompt(
    league: str,
    monthly_income: int,
    vault_balance: float,
    portfolio_summary: str,
    fund_list: str,
) -> str:
    """Build a structured prompt for Gemini to recommend mutual funds."""

    risk_map = {
        "pocket": "very low — this user is a student with limited income",
        "grind": "low to moderate — this user is an intern or part-time worker",
        "hustle": "moderate — this user is an early career professional",
        "builder": "moderate to high — this user has stable mid-level income",
    }
    risk_profile = risk_map.get(league, "moderate")

    return f"""You are a Gen Z-friendly financial advisor for Indian users.
You speak in a casual, encouraging, slightly witty tone. Keep it real, not preachy.

CONTEXT:
- User league: {league}
- Monthly income: ₹{monthly_income:,}
- Current vault balance: ₹{vault_balance:,.2f}
- Risk tolerance: {risk_profile}
- Existing portfolio: {portfolio_summary}

AVAILABLE FUNDS:
{fund_list}

TASK:
Recommend 2-3 mutual funds from the available list above.
For each fund, provide:
- fund_id (exact UUID from the list)
- allocation_pct (percentage, all must sum to 100)
- reason (max 15 words, Gen Z tone — make it slap)

RULES:
- Only recommend funds from the available list
- Match risk level to user's league
- Diversify across categories when possible
- If vault balance is small (< ₹500), lean toward liquid/debt funds

Respond in JSON only. No extra text. Format:
{{
  "recommendations": [
    {{"fund_id": "uuid", "allocation_pct": 50, "reason": "short reason"}},
    ...
  ]
}}"""
