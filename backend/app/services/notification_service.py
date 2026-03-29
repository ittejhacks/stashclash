"""Notification service — creates and retrieves in-app notifications."""

from uuid import UUID

from sqlalchemy import select, func, desc, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification


async def create_notification(
    db: AsyncSession,
    user_id: UUID,
    title: str,
    message: str,
    notif_type: str,
) -> Notification:
    """Create a new notification for a user."""
    notif = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=notif_type,
    )
    db.add(notif)
    await db.flush()
    return notif


async def get_notification_feed(db: AsyncSession, user_id: UUID, limit: int = 30) -> dict:
    """Get user's notification feed with unread count."""
    result = await db.execute(
        select(Notification)
        .where(Notification.user_id == user_id)
        .order_by(desc(Notification.created_at))
        .limit(limit)
    )
    notifications = result.scalars().all()

    unread_result = await db.execute(
        select(func.count())
        .select_from(Notification)
        .where(Notification.user_id == user_id, Notification.is_read == False)
    )
    unread_count = unread_result.scalar() or 0

    return {
        "notifications": notifications,
        "unread_count": unread_count,
    }


async def mark_all_read(db: AsyncSession, user_id: UUID):
    """Mark all notifications as read for a user."""
    await db.execute(
        update(Notification)
        .where(Notification.user_id == user_id, Notification.is_read == False)
        .values(is_read=True)
    )
    await db.flush()
