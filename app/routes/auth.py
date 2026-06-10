from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.db.deps import get_db
from app.services.auth_service import login_user, signup_user
from app.core.limiter import limiter
from fastapi import Request
from app.core.security import create_access_token
from jose import jwt
import os
from app.models.user import User
from app.db.deps import get_current_user
from app.core.redis import redis_client
from fastapi import Request
from app.core.rate_limiter import rate_limit
from jose import JWTError


SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"


router = APIRouter(prefix="/auth")

@router.post("/signup")
def signup(name: str, email: str, password: str, db: Session = Depends(get_db)):
    return signup_user(db, name, email, password)

@router.post("/login")
def login(request: Request, email: str, password: str, response: Response, db: Session = Depends(get_db)):
    key = f"rate_limit:ip:{request.client.host}"
    rate_limit(redis_client, key, limit=10)

    result = login_user(db, email, password)

    response.set_cookie(
        key="refresh_token",
        value=result["refresh_token"],
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return {"access_token": result["access_token"]}



@router.post("/refresh")
def refresh(request: Request, db: Session = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        raise HTTPException(status_code=401, detail="No refresh token")

    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user_id = payload["user_id"]

    user = db.query(User).filter(User.id == user_id).first()

    if not user or user.refresh_token != refresh_token:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    new_access = create_access_token({"user_id": str(user.id)})

    return {"access_token": new_access}


@router.post("/logout")
def logout(response: Response, user=Depends(get_current_user), db: Session = Depends(get_db)):

    user_db = db.query(User).filter(User.id == user["user_id"]).first()
    user_db.refresh_token = None
    db.commit()

    response.delete_cookie("refresh_token")

    return {"message": "Logged out"}