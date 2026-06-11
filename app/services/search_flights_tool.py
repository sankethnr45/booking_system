from langchain.tools import tool
from app.services.flight_service import get_flights
from app.db.database import SessionLocal

@tool("search_flights_tool")
def search_flights_tool(source: str, destination: str, date: str):
    """Search flights by source, destination and date.

    This tool creates a DB session, calls the existing get_flights function
    and returns the resulting list of flight dicts.
    """
    db = SessionLocal()
    try:
        flights = get_flights(db, source, destination, date)
        return flights
    finally:
        db.close()
