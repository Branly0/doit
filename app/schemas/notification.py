import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NotificationCreate(BaseModel):
    recipient_id: uuid.UUID
    title: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1)


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    recipient_id: uuid.UUID
    title: str
    message: str
    created_at: datetime
    read_at: datetime | None
