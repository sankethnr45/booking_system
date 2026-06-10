from app.core.celery_app import celery_app

@celery_app.task
def send_booking_confirmation(user_id: str, flight_id: str):
    print(f"Booking confirmed for user {user_id} on flight {flight_id}")