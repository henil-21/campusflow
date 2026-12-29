import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RegistrationResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    event_id: uuid.UUID
    ticket_code: str

    model_config = ConfigDict(from_attributes=True)


class SavedEventResponse(BaseModel):
    user_id: uuid.UUID
    event_id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)