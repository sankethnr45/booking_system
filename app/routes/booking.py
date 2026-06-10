from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.db.deps import get_db
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import create_booking
from app.db.deps import get_current_user
from app.core.limiter import limiter
from app.core.rate_limiter import rate_limit
from app.core.redis import redis_client

router = APIRouter(prefix="/bookings")


@router.post("/")
def book_flight(
    request: Request,
    booking: BookingCreate,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = user["user_id"]

    key = f"rate_limit:user:{user_id}"
    rate_limit(redis_client, key, limit=5)

    return create_booking(db, user_id, booking)