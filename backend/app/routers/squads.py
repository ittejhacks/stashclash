"""Squads router — social competition groups."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.common import SquadCreate, SquadJoin
from app.services.squad_service import create_squad, join_squad, get_user_squad

router = APIRouter(prefix="/squads", tags=["squads"])


@router.post("/create")
async def create(
    body: SquadCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new squad. User becomes the leader."""
    try:
        squad = await create_squad(db, user, body.name)
        result = await get_user_squad(db, user.id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/join")
async def join(
    body: SquadJoin,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Join a squad via invite code."""
    try:
        await join_squad(db, user, body.invite_code)
        result = await get_user_squad(db, user.id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/me")
async def my_squad(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the user's squad with member scores."""
    result = await get_user_squad(db, user.id)
    if not result:
        return {"squad": None, "message": "You are not in a squad yet"}
    return result
