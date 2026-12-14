from pydantic import BaseModel


class CreateCategory(BaseModel):
    name: str
    description: str
    display_order: int


class UpdateCategory(BaseModel):
    name: str
    description: str
    display_order: int


class CreateMenuItem(BaseModel):
    category_id: str
    name: str
    description: str
    price: float
    currency: str
    image_url: str
    preparation_time_minutes: int
    is_vegetarian: bool
    spice_level: int
    allergens: list[str]
    is_available: bool


class UpdateMenuItem(BaseModel):
    name: str
    price: float
    description: str


class ChangeAvailability(BaseModel):
    is_available: bool
    reason: str
