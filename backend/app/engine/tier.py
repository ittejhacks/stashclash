"""Tier engine — maps drip score to tier label."""

TIERS = [
    {"min": 0, "max": 20, "key": "broke_era", "label": "Broke Era", "emoji": "💀", "vibe": "your vault is crying rn"},
    {"min": 21, "max": 40, "key": "grinding", "label": "Grinding", "emoji": "🫡", "vibe": "respect the hustle"},
    {"min": 41, "max": 60, "key": "building_different", "label": "Building Different", "emoji": "🧱", "vibe": "moves are being made"},
    {"min": 61, "max": 80, "key": "quietly_wealthy", "label": "Quietly Wealthy", "emoji": "🤫", "vibe": "silent flex activated"},
    {"min": 81, "max": 100, "key": "legacy_mode", "label": "Legacy Mode", "emoji": "👑", "vibe": "generational behavior"},
]


def get_tier(drip_score: int) -> str:
    """Return tier key from drip score (0-100)."""
    score = max(0, min(100, drip_score))
    for tier in TIERS:
        if tier["min"] <= score <= tier["max"]:
            return tier["key"]
    return "broke_era"


def get_tier_info(tier_key: str) -> dict:
    """Get full tier display info."""
    for tier in TIERS:
        if tier["key"] == tier_key:
            return tier
    return TIERS[0]


def check_tier_change(old_score: int, new_score: int) -> tuple[bool, str, str]:
    """Check if score change causes a tier transition. Returns (changed, old_tier, new_tier)."""
    old_tier = get_tier(old_score)
    new_tier = get_tier(new_score)
    return old_tier != new_tier, old_tier, new_tier
