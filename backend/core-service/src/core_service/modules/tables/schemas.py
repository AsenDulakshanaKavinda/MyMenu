
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DiningTableCreate(BaseModel):
    table_number: str = Field(min_length=1, max_length=20)
    name: str | None = Field(default=None, max_length=100)
    capacity: int = Field(default=4, ge=1, le=100)
    location: str | None = Field(default=None, max_length=100)


class DiningTableUpdate(BaseModel):
    table_number: str | None = Field(default=None, min_length=1, max_length=20)
    name: str | None = Field(default=None, max_length=100)
    capacity: int | None = Field(default=None, ge=1, le=100)
    location: str | None = Field(default=None, max_length=100)
    is_active: bool | None = None


class DiningTableResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    restaurant_id: uuid.UUID
    table_number: str
    name: str | None
    capacity: int
    location: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class QRCodeResponse(BaseModel):
    table_id: uuid.UUID
    restaurant_id: uuid.UUID
    qr_url: str
    expires_at: datetime | None


class GuestSessionCreate(BaseModel):
    qr_token: str = Field(min_length=20, max_length=200)


class GuestSessionResponse(BaseModel):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    table_id: uuid.UUID
    session_token: str
    expires_at: datetime


class TableSessionDetails(BaseModel):
    id: uuid.UUID
    restaurant_id: uuid.UUID
    table_id: uuid.UUID
    status: str
    expires_at: datetime
    created_at: datetime
