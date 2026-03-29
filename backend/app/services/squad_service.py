"""Squad service — create, join, and view squads."""

import secrets
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.squad import Squad, SquadMember


async def create_squad(db: AsyncSession, user: User, name: str) -> Squad:
    """Create a new squad and make the user the leader."""
    # Check if user is already in a squad
    existing = await get_user_squad(db, user.id)
    if existing:
        raise ValueError("You are already in a squad")

    invite_code = secrets.token_urlsafe(6).upper()[:8]

    squad = Squad(
        name=name,
        invite_code=invite_code,
        created_by=user.id,
    )
    db.add(squad)
    await db.flush()

    member = SquadMember(
        squad_id=squad.id,
        user_id=user.id,
        role="leader",
    )
    db.add(member)
    await db.flush()

    return squad


async def join_squad(db: AsyncSession, user: User, invite_code: str) -> Squad:
    """Join a squad via invite code."""
    existing = await get_user_squad(db, user.id)
    if existing:
        raise ValueError("You are already in a squad")

    result = await db.execute(select(Squad).where(Squad.invite_code == invite_code))
    squad = result.scalar_one_or_none()
    if not squad:
        raise ValueError("Invalid invite code")

    # Check member count (max 10)
    count_result = await db.execute(
        select(SquadMember).where(SquadMember.squad_id == squad.id)
    )
    members = count_result.scalars().all()
    if len(members) >= 10:
        raise ValueError("Squad is full (max 10 members)")

    member = SquadMember(
        squad_id=squad.id,
        user_id=user.id,
        role="member",
    )
    db.add(member)
    await db.flush()

    return squad


async def get_user_squad(db: AsyncSession, user_id: UUID) -> dict | None:
    """Get the squad a user belongs to, with member details."""
    result = await db.execute(
        select(SquadMember).where(SquadMember.user_id == user_id)
    )
    membership = result.scalar_one_or_none()
    if not membership:
        return None

    squad_result = await db.execute(select(Squad).where(Squad.id == membership.squad_id))
    squad = squad_result.scalar_one_or_none()
    if not squad:
        return None

    members_result = await db.execute(
        select(SquadMember, User)
        .join(User, SquadMember.user_id == User.id)
        .where(SquadMember.squad_id == squad.id)
    )
    members = [
        {
            "user_id": u.id,
            "display_name": u.display_name,
            "drip_score": u.drip_score,
            "tier": u.tier,
            "role": sm.role,
            "joined_at": sm.joined_at,
        }
        for sm, u in members_result.all()
    ]
    members.sort(key=lambda m: m["drip_score"], reverse=True)

    return {
        "id": squad.id,
        "name": squad.name,
        "invite_code": squad.invite_code,
        "members": members,
        "created_at": squad.created_at,
    }
