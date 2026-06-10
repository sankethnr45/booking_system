from fastapi import FastAPI
from app.db.init_db import init_db
from app.routes import flights, booking, auth
from app.core.limiter import limiter
from slowapi.middleware import SlowAPIMiddleware

app = FastAPI()
from app.core.limiter import limiter
from slowapi.middleware import SlowAPIMiddleware
app.include_router(flights.router)
app.include_router(booking.router)
app.include_router(auth.router)
init_db()

@app.get("/")
def root():
    return {"message": "Running"}