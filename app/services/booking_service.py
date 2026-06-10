from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.flight import Flight
from app.models.booking import Booking
from app.schemas.booking import BookingCreate
from fastapi import HTTPException
from datetime import datetime
from app.core.redis import redis_client
from app.tasks.booking_tasks import send_booking_confirmation


def create_booking(db: Session, user_id, booking_data: BookingCreate):

    try:
        # 1️⃣ Lock the flight row
        flight = db.execute(
            select(Flight)
            .where(Flight.id == booking_data.flight_id)
            .with_for_update()
        ).scalar_one_or_none()

        if not flight:
            raise HTTPException(status_code=404, detail="Flight not found")

        # 2️⃣ Check seats
        if flight.available_seats < booking_data.seats:
            raise HTTPException(status_code=400, detail="Not enough seats")

        # 3️⃣ Validate price
        if flight.price != booking_data.price:
            raise HTTPException(status_code=400, detail="Price changed")

        # 4️⃣ Update seats
        flight.available_seats -= booking_data.seats

        # 5️⃣ Create booking
        new_booking = Booking(
            user_id=user_id,
            flight_id=flight.id,
            seats=booking_data.seats,
            price=booking_data.price,
            created_at=datetime.utcnow()
        )

        db.add(new_booking)

        # 6️⃣ Commit
        db.commit()
        cache_key = f"flight:{flight.source}:{flight.destination}:{flight.departure_time.date()}"
        redis_client.delete(cache_key)
        db.refresh(new_booking)

        send_booking_confirmation.delay(user_id, new_booking.flight_id)

        return new_booking

    except Exception as e:
        db.rollback()
        raise e