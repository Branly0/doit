import uuid
from datetime import datetime, time

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.todo import TodoType


class TodoFields(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    priority: int = Field(default=0, ge=0)
    type: TodoType
    frequency: str | None = Field(default=None, min_length=1, max_length=100)
    preferred_time: time | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    notes: str | None = None
    is_done: bool = False

    @model_validator(mode="after")
    def validate_type_fields(self) -> "TodoFields":
        if self.type is TodoType.recurring:
            if not self.frequency or self.preferred_time is None:
                raise ValueError("recurring todos require frequency and preferred_time")
            if self.start_time is not None or self.end_time is not None:
                raise ValueError("recurring todos cannot have start_time or end_time")
        elif self.type is TodoType.one_time:
            if self.start_time is None or self.end_time is None:
                raise ValueError("one_time todos require start_time and end_time")
            if self.end_time <= self.start_time:
                raise ValueError("end_time must be after start_time")
            if self.frequency is not None or self.preferred_time is not None:
                raise ValueError("one_time todos cannot have frequency or preferred_time")
        else:
            if any(
                value is not None
                for value in (self.frequency, self.preferred_time, self.start_time, self.end_time)
            ):
                raise ValueError("continuous todos cannot have scheduling fields")
        return self


class TodoCreate(TodoFields):
    user_id: uuid.UUID


class TodoUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    priority: int | None = Field(default=None, ge=0)
    type: TodoType | None = None
    frequency: str | None = Field(default=None, min_length=1, max_length=100)
    preferred_time: time | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    notes: str | None = None
    is_done: bool | None = None


class TodoRead(TodoFields):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
