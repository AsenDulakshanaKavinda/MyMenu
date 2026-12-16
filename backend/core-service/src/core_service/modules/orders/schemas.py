from uuid import UUID

from pydantic import BaseModel

class StartCookingRequest(BaseModel):
    restaurant_id: UUID
    staff_id: UUID

class MakeReadyRequest(BaseModel):
    restaurant_id: UUID
    staff_id: UUID

class CompleteOrderRequest(BaseModel):
    restaurant_id: UUID
    staff_id: UUID

class CancelOrderRequest(BaseModel):
    restaurant_id: UUID
    staff_id: UUID
    reason: str

class RejectOrderRequest(BaseModel):
    restaurant_id: UUID
    staff_id: UUID
    reason: str
