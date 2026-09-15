import uuid

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.notification import NotificationCreate, NotificationRead
from app.services.notifications import create_notification, list_notifications
from app.websocket import notification_manager

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("", response_model=NotificationRead, status_code=status.HTTP_201_CREATED)
async def create(
    payload: NotificationCreate, session: AsyncSession = Depends(get_db)
) -> NotificationRead:
    notification = await create_notification(session, payload)
    response = NotificationRead.model_validate(notification)
    await notification_manager.broadcast(response)
    return response


@router.get("", response_model=list[NotificationRead])
async def list_for_recipient(
    recipient_id: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
) -> list[NotificationRead]:
    notifications = await list_notifications(session, recipient_id, limit, offset)
    return [NotificationRead.model_validate(item) for item in notifications]


@router.websocket("/ws/{recipient_id}")
async def notifications_websocket(websocket: WebSocket, recipient_id: uuid.UUID) -> None:
    await notification_manager.connect(recipient_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await notification_manager.disconnect(recipient_id, websocket)
