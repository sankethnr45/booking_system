from fastapi import FastAPI
from app.db.init_db import init_db
from app.routes import flights, booking, auth
from app.core.limiter import limiter
from slowapi.middleware import SlowAPIMiddleware
import time
import os

app = FastAPI()
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.include_router(flights.router)
app.include_router(booking.router)
app.include_router(auth.router)

# Defer DB initialization to startup event and add retry/backoff so app can run
# outside Docker (local dev) without hard-failing when DB host is not resolvable yet.
@app.on_event("startup")
def on_startup() -> None:
    retries = int(os.getenv("DB_INIT_RETRIES", "5"))
    base_delay = float(os.getenv("DB_INIT_BACKOFF", "1"))
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            init_db()
            return
        except Exception as e:
            last_exc = e
            if attempt == retries:
                # re-raise so the process fails visibly if DB never becomes available
                raise
            delay = base_delay * (2 ** (attempt - 1))
            time.sleep(delay)

@app.get("/")
def root():
    return {"message": "Running"}