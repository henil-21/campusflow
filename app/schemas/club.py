import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ClubCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    slug: str = Field(..., min_length=2, max_length=120, pattern=r"^[a-z0-9-]+$")
    description: str | None = Field(default=None, max_length=1000)
    category: str = Field(..., min_length=2, max_length=60)


class ClubResponse(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    category: str
    owner_id: uuid.UUID | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)