from sqlalchemy import Column, Integer, TIMESTAMP, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.db.database import Base

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    flight_id = Column(UUID(as_uuid=True), ForeignKey("flights.id"))
    seats = Column(Integer, nullable=False)
    price = Column(Integer, nullable=False)
    status = Column(String, default="CONFIRMED")
    created_at = Column(TIMESTAMP)