import enum
from sqlalchemy import Column, Integer, String, Boolean, Enum, DateTime, func
from app.db.base import Base

class Role(str, enum.Enum):
    ADMIN = "ADMIN"
    CANDIDATE = "CANDIDATE"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(Role), nullable=False, default=Role.CANDIDATE)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
