import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification
from app.schemas.notification import NotificationCreate


async def create_notification(session: AsyncSession, data: NotificationCreate) -> Notification:
    notification = Notification(**data.model_dump())
    session.add(notification)
    await session.commit()
    await session.refresh(notification)
    return notification


async def list_notifications(
    session: AsyncSession, recipient_id: uuid.UUID, limit: int, offset: int
) -> list[Notification]:
    result = await session.scalars(
        select(Notification)
        .where(Notification.recipient_id == recipient_id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result)
