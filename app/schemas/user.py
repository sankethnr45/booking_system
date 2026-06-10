from pydantic import BaseModel, EmailStr
from datetime import datetime
from uuid import UUID

# Base (shared fields)
class UserBase(BaseModel):
    email: EmailStr
    name: str


# Request schema
class UserCreate(UserBase):
    password: str


# Response schema
class UserResponse(UserBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True   # important for ORM