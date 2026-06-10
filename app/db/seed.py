from app.db.database import SessionLocal
from app.models.flight import Flight
from app.models.user import User
from datetime import datetime
import uuid

db = SessionLocal()

# Create user
user = User(
    id=uuid.uuid4(),
    name="Sanketh",
    email="test@mail.com",
    password="hashed_password",
    created_at=datetime.utcnow()
)

# Create flights
flight1 = Flight(
    id=uuid.uuid4(),
    source="BLR",
    destination="DEL",
    departure_time=datetime(2026, 4, 1, 10, 0),
    arrival_time=datetime(2026, 4, 1, 13, 0),
    total_seats=2,
    available_seats=2,
    price=5000
)

flight2 = Flight(
    id=uuid.uuid4(),
    source="BLR",
    destination="DEL",
    departure_time=datetime(2026, 4, 1, 15, 0),
    arrival_time=datetime(2026, 4, 1, 18, 0),
    total_seats=1,
    available_seats=1,
    price=6000
)

db.add(user)
db.add(flight1)
db.add(flight2)

db.commit()
db.close()

print("Seed data inserted")