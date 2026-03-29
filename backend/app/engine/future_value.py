"""Future value projection — estimates what today's savings could be worth at age 60."""


def estimate_future_value(
    current_savings: float,
    monthly_save_rate: float,
    current_age: int = 22,
    retirement_age: int = 60,
    annual_return: float = 0.12,
) -> float:
    """
    Compound growth projection:
    FV = current_savings × (1 + r)^n + monthly × [((1 + r)^n - 1) / r]

    Where:
    - r = monthly return rate
    - n = months until retirement
    """
    years = max(0, retirement_age - current_age)
    months = years * 12
    monthly_rate = annual_return / 12

    if monthly_rate == 0 or months == 0:
        return round(current_savings + (monthly_save_rate * months), 2)

    # Future value of lump sum
    fv_lump = current_savings * ((1 + monthly_rate) ** months)

    # Future value of monthly contributions
    fv_annuity = monthly_save_rate * (((1 + monthly_rate) ** months - 1) / monthly_rate)

    return round(fv_lump + fv_annuity, 2)


def estimate_age_from_persona(persona: str) -> int:
    """Rough age estimate from persona — used for future value projection."""
    age_map = {
        "student": 20,
        "intern": 21,
        "early_jobber": 24,
        "mid_level": 28,
    }
    return age_map.get(persona, 22)
