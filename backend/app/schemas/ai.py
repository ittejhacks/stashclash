"""AI recommendation schemas."""

from uuid import UUID

from pydantic import BaseModel


class FundRecommendation(BaseModel):
    fund_id: UUID
    fund_name: str
    allocation_pct: float
    reason: str  # Gen Z-toned one-liner


class AIRecommendationResponse(BaseModel):
    recommendations: list[FundRecommendation]
    disclaimer: str = "This is simulated. Not real financial advice. For demo purposes only."
    source: str = "gemini"  # gemini | fallback
