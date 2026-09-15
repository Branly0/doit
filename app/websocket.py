import asyncio
import uuid
from collections import defaultdict

from fastapi import WebSocket, WebSocketDisconnect

from app.schemas.notification import NotificationRead


class NotificationConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[uuid.UUID, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, recipient_id: uuid.UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections[recipient_id].add(websocket)

    async def disconnect(self, recipient_id: uuid.UUID, websocket: WebSocket) -> None:
        async with self._lock:
            connections = self._connections.get(recipient_id)
            if connections is None:
                return
            connections.discard(websocket)
            if not connections:
                self._connections.pop(recipient_id, None)

    async def broadcast(self, notification: NotificationRead) -> None:
        async with self._lock:
            connections = list(self._connections.get(notification.recipient_id, ()))
        for websocket in connections:
            try:
                await websocket.send_json(notification.model_dump(mode="json"))
            except (RuntimeError, WebSocketDisconnect):
                await self.disconnect(notification.recipient_id, websocket)


notification_manager = NotificationConnectionManager()
