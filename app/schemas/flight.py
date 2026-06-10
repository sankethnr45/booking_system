from pydantic import BaseModel
from datetime import datetime
from uuid import UUID

class FlightBase(BaseModel):
    source: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    price: int


class FlightCreate(FlightBase):
    total_seats: int


class FlightResponse(FlightBase):
    id: UUID
    available_seats: int

    class Config:
        from_attributes = True