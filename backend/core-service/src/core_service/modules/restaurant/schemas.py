from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AddressCreate(BaseModel):
    line1: Optional[str] = Field(default=None, max_length=255)
    line2: Optional[str] = Field(default=None, max_length=255)
    city: Optional[str] = Field(default=None, max_length=100)
    country: str = Field(default="Sri Lanka", max_length=100)


class RestaurantCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=200)
    slug: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = None
    phone: Optional[str] = Field(default=None, max_length=30)
    email: Optional[EmailStr] = Field(default=None, max_length=255)
    address: Optional[AddressCreate] = None
    currency: str = Field(default="LKR", min_length=3, max_length=3)
    timezone: str = Field(default="Asia/Colombo", max_length=100)
    status: str = Field(default="active", max_length=30)
