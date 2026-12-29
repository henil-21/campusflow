import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.event import EventCategory, EventStatus


class EventCreateRequest(BaseModel):
    club_id: uuid.UUID
    title: str = Field(..., min_length=3, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    category: EventCategory
    venue: str = Field(..., min_length=2, max_length=160)
    start_time: datetime
    end_time: datetime
    registration_deadline: datetime
    capacity: int = Field(..., gt=0)
    status: EventStatus = EventStatus.published
    requires_approval: bool = False


class EventUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    category: EventCategory | None = None
    venue: str | None = Field(default=None, min_length=2, max_length=160)
    start_time: datetime | None = None
    end_time: datetime | None = None
    registration_deadline: datetime | None = None
    capacity: int | None = Field(default=None, gt=0)
    status: EventStatus | None = None
    requires_approval: bool | None = None


class EventResponse(BaseModel):
    id: uuid.UUID
    club_id: uuid.UUID
    title: str
    description: str | None
    category: EventCategory
    venue: str
    start_time: datetime
    end_time: datetime
    registration_deadline: datetime
    capacity: int
    status: EventStatus
    requires_approval: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)