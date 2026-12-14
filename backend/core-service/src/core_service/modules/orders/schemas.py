

from pydantic import BaseModel


class AcceptOrderRequest(BaseModel):
    estimated_preparation_minutes: int

class RejectOrderRequest(BaseModel):
    reason: str

class StartPreparationRequest(BaseModel):
    station: str

class MakeOrderReadyRequest(BaseModel):
    notes: str

class CompleteOrderRequest(BaseModel):
    completion_note: str

class CancleOrderRequest(BaseModel):
    reason: str
