
import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


# -------------------------
# Category schemas
# -------------------------

class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None
    display_order: int = Field(default=0, ge=0)


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    display_order: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    restaurant_id: uuid.UUID
    name: str
    description: str | None
    display_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


# -------------------------
# Menu item schemas
# -------------------------

class MenuItemCreate(BaseModel):
    category_id: uuid.UUID
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="LKR", min_length=3, max_length=3)
    image_url: HttpUrl | None = None
    preparation_time_minutes: int | None = Field(default=None, ge=0)
    is_vegetarian: bool = False
    spice_level: int | None = Field(default=None, ge=0, le=5)
    allergens: list[str] = Field(default_factory=list)


class MenuItemUpdate(BaseModel):
    category_id: uuid.UUID | None = None
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    image_url: HttpUrl | None = None
    preparation_time_minutes: int | None = Field(default=None, ge=0)
    is_vegetarian: bool | None = None
    spice_level: int | None = Field(default=None, ge=0, le=5)
    allergens: list[str] | None = None
    is_active: bool | None = None


class MenuItemAvailabilityUpdate(BaseModel):
    is_available: bool


class MenuItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    restaurant_id: uuid.UUID
    category_id: uuid.UUID
    name: str
    description: str | None
    price: Decimal
    currency: str
    image_url: str | None
    preparation_time_minutes: int | None
    is_vegetarian: bool
    spice_level: int | None
    allergens: list[str]
    is_available: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime


# -------------------------
# Public menu schemas
# -------------------------

class PublicMenuResponse(BaseModel):
    restaurant_id: uuid.UUID
    restaurant_name: str
    categories: list[CategoryResponse]
    items: list[MenuItemResponse]
