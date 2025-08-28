from datetime import datetime
from pydantic import BaseModel, EmailStr
from enum import Enum

class Role(str, Enum):
    ADMIN = "ADMIN"
    CANDIDATE = "CANDIDATE"

class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: Role
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True  # Pydantic v2: can read ORM objects

