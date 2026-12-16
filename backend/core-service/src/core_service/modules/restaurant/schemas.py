import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RestaurantCreate(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=200)]
    slug: Annotated[str, Field(min_length=2, max_length=150)]
    description: str | None = None

    phone: str | None = None
    email: EmailStr | None = None

    address_line1: str | None = None
    address_line2: str | None = None
    city: str | None = None
    country: str = "Sri Lanka"

    currency: str = "LKR"
    timezone: str = "Asia/Colombo"


class RestaurantUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    description: str | None = None
    phone: str | None = None
    email: EmailStr | None = None

    address_line1: str | None = None
    address_line2: str | None = None
    city: str | None = None
    country: str | None = None

    currency: str | None = Field(default=None, min_length=3, max_length=3)
    timezone: str | None = None


class RestaurantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    phone: str | None
    email: str | None
    address_line1: str | None
    address_line2: str | None
    city: str | None
    country: str
    currency: str
    timezone: str
    status: str


class RestaurantMemberInvite(BaseModel):
    user_id: uuid.UUID
    role: Annotated[str, Field(pattern=r"^(owner|manager|staff|cashier|chef)$")]


class RestaurantMemberRoleUpdate(BaseModel):
    role: Annotated[str, Field(pattern=r"^(owner|manager|staff|cashier|chef)$")]


class RestaurantMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    restaurant_id: uuid.UUID
    user_id: uuid.UUID
    role: str
    status: str
    invited_by: uuid.UUID | None


class RestaurantSettingsUpdate(BaseModel):
    accepting_orders: bool | None = None

    default_preparation_time_minutes: int | None = Field(
        default=None,
        ge=1,
        le=300,
    )

    allow_customer_cancellation: bool | None = None

    supported_languages: list[str] | None = None

    tax_percentage: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
        decimal_places=2,
    )


class RestaurantSettingsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    restaurant_id: uuid.UUID
    accepting_orders: bool
    default_preparation_time_minutes: int
    allow_customer_cancellation: bool
    supported_languages: list[str]
    tax_percentage: Decimal
