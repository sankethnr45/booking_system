import json
from sqlalchemy.orm import Session
from app.models.flight import Flight
from app.core.redis import redis_client


def get_flights(db: Session, source: str, destination: str, date: str):

    # 🔑 cache key
    cache_key = f"flights:{source}:{destination}:{date}"

    # 1️⃣ Check cache
    try:
        cached_data = redis_client.get(cache_key)
        if cached_data:
            return json.loads(cached_data)
    except Exception:
        pass  # Redis failed → fallback to DB


    # 2️⃣ Query DB
    flights = db.query(Flight).filter(
        Flight.source == source,
        Flight.destination == destination
    ).all()

    # 3️⃣ Convert to dict
    result = []
    for flight in flights:
        result.append({
            "id": str(flight.id),
            "source": flight.source,
            "destination": flight.destination,
            "price": flight.price,
            "available_seats": flight.available_seats
        })

    # 4️⃣ Store in cache (TTL = 300 sec)
    redis_client.setex(cache_key, 300, json.dumps(result))

    return result