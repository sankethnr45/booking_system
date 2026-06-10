from pydantic import BaseModel
from datetime import datetime
from uuid import UUID

class BookingCreate(BaseModel):
    flight_id: UUID
    seats: int
    price: int


class BookingResponse(BaseModel):
    id: UUID
    user_id: UUID
    flight_id: UUID
    seats: int
    price: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True