from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi import Limiter
from fastapi import Request
from jose import jwt
import os

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

def user_key_func(request: Request):
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return "anonymous"

    try:
        token = auth_header.split(" ")[1]
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("user_id", "anonymous")
    except:
        return "anonymous"


limiter = Limiter(key_func=user_key_func)

