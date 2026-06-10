import time
from fastapi import HTTPException

def rate_limit(redis, key: str, limit: int, window: int = 60):
    current = redis.incr(key)

    if current == 1:
        redis.expire(key, window)

    if current > limit:
        raise HTTPException(status_code=429, detail="Too many requests")