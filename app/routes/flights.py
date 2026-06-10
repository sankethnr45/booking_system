from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.deps import get_db
from app.services.flight_service import get_flights

router = APIRouter(prefix="/flights")


@router.get("/")
def search_flights(
    source: str,
    destination: str,
    date: str,
    db: Session = Depends(get_db)
):
    return get_flights(db, source, destination, date)