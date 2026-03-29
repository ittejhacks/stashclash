"""Notifications router — in-app notification feed."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.notification_service import get_notification_feed, mark_all_read

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("")
async def feed(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get notification feed with unread count."""
    result = await get_notification_feed(db, user.id)
    return {
        "notifications": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "type": n.type,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat(),
            }
            for n in result["notifications"]
        ],
        "unread_count": result["unread_count"],
    }


@router.post("/read-all")
async def read_all(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Mark all notifications as read."""
    await mark_all_read(db, user.id)
    return {"status": "ok"}
