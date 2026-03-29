"""League assignment engine — maps persona + income to league."""

LEAGUES = {
    "pocket": {"label": "Pocket League", "emoji": "🪙", "max_income": 5000},
    "grind": {"label": "Grind League", "emoji": "⚡", "max_income": 15000},
    "hustle": {"label": "Hustle League", "emoji": "🔥", "max_income": 40000},
    "builder": {"label": "Builder League", "emoji": "🏗️", "max_income": float("inf")},
}


def assign_league(persona: str, monthly_income: int) -> str:
    """
    Assign league based on persona and monthly income.
    Students always go to Pocket League regardless of income.
    """
    if persona == "student":
        return "pocket"

    if monthly_income <= 5000:
        return "pocket"
    elif monthly_income <= 15000:
        return "grind"
    elif monthly_income <= 40000:
        return "hustle"
    else:
        return "builder"


def get_league_info(league: str) -> dict:
    """Get display info for a league."""
    return LEAGUES.get(league, LEAGUES["pocket"])
