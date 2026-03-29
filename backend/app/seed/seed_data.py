"""Seed data — demo funds and test users for hackathon demo."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.investment import Fund


DEMO_FUNDS = [
    {
        "name": "StashClash Liquid Fund",
        "category": "liquid",
        "risk_level": "low",
        "simulated_nav": 10.5432,
        "simulated_1y_return": 6.5,
        "simulated_3y_return": 6.2,
        "description": "Park your cash safely. Liquid, low-risk, always available.",
    },
    {
        "name": "Nifty 50 Index Fund",
        "category": "equity",
        "risk_level": "medium",
        "simulated_nav": 245.7800,
        "simulated_1y_return": 14.2,
        "simulated_3y_return": 12.8,
        "description": "Track India's top 50 companies. Classic wealth builder.",
    },
    {
        "name": "Blue Chip Growth Fund",
        "category": "equity",
        "risk_level": "medium",
        "simulated_nav": 89.3400,
        "simulated_1y_return": 16.5,
        "simulated_3y_return": 13.1,
        "description": "Large-cap stability with growth potential. For the long game.",
    },
    {
        "name": "Balanced Hybrid Fund",
        "category": "hybrid",
        "risk_level": "medium",
        "simulated_nav": 56.1200,
        "simulated_1y_return": 11.3,
        "simulated_3y_return": 10.7,
        "description": "60-40 equity-debt mix. Best of both worlds.",
    },
    {
        "name": "Short Duration Debt Fund",
        "category": "debt",
        "risk_level": "low",
        "simulated_nav": 32.4500,
        "simulated_1y_return": 7.8,
        "simulated_3y_return": 7.5,
        "description": "Steady returns with minimal drama. Sleep well money.",
    },
    {
        "name": "Small Cap Rocket Fund",
        "category": "equity",
        "risk_level": "high",
        "simulated_nav": 142.6700,
        "simulated_1y_return": 22.1,
        "simulated_3y_return": 18.4,
        "description": "High risk, high reward. Only for the brave ones. 🚀",
    },
    {
        "name": "Mid Cap Opportunities Fund",
        "category": "equity",
        "risk_level": "high",
        "simulated_nav": 178.9200,
        "simulated_1y_return": 19.7,
        "simulated_3y_return": 15.9,
        "description": "Mid-cap companies with breakout potential.",
    },
    {
        "name": "Dynamic Asset Allocation Fund",
        "category": "hybrid",
        "risk_level": "medium",
        "simulated_nav": 45.6700,
        "simulated_1y_return": 12.1,
        "simulated_3y_return": 11.4,
        "description": "Automatically shifts between equity and debt. Set it and forget it.",
    },
    {
        "name": "Corporate Bond Fund",
        "category": "debt",
        "risk_level": "low",
        "simulated_nav": 28.3400,
        "simulated_1y_return": 8.2,
        "simulated_3y_return": 7.9,
        "description": "Top-rated corporate bonds. Safe and reliable income.",
    },
    {
        "name": "ESG Conscious Fund",
        "category": "equity",
        "risk_level": "medium",
        "simulated_nav": 67.8900,
        "simulated_1y_return": 13.4,
        "simulated_3y_return": 11.8,
        "description": "Invest in companies that give a damn. Profit with purpose. 🌱",
    },
    {
        "name": "Flexi Cap All-Rounder",
        "category": "equity",
        "risk_level": "medium",
        "simulated_nav": 112.4500,
        "simulated_1y_return": 15.8,
        "simulated_3y_return": 13.5,
        "description": "Large, mid, small — the fund manager picks the best across all caps.",
    },
    {
        "name": "Overnight Safe Harbor Fund",
        "category": "liquid",
        "risk_level": "low",
        "simulated_nav": 10.0100,
        "simulated_1y_return": 5.8,
        "simulated_3y_return": 5.5,
        "description": "Ultra-safe overnight instruments. Zero stress parking.",
    },
]


async def seed_funds(db: AsyncSession) -> int:
    """Seed demo mutual funds. Skips if funds already exist."""
    result = await db.execute(select(Fund).limit(1))
    if result.scalar_one_or_none():
        return 0  # Already seeded

    count = 0
    for fund_data in DEMO_FUNDS:
        fund = Fund(**fund_data)
        db.add(fund)
        count += 1

    await db.flush()
    return count


async def seed_all(db: AsyncSession) -> dict:
    """Run all seed operations."""
    funds_created = await seed_funds(db)
    return {
        "funds_created": funds_created,
        "status": "seeded" if funds_created > 0 else "already_seeded",
    }
