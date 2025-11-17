# backend/app/models/user.py - FIXED
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text
from sqlalchemy.sql import func
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# Import the shared Base
from app.utils.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone_number = Column(String(20), unique=True, index=True)
    student_id = Column(String(50), unique=True, index=True)
    school_id = Column(Integer, nullable=False)
    wallet_address = Column(String(42), unique=True, index=True)
    display_name = Column(String(100), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    verification_token = Column(String(100))
    profile_picture = Column(Text)
    is_content_creator = Column(Boolean, default=False)
    reputation_score = Column(Float, default=0.0)
    tokens_earned = Column(Float, default=0.0)
    tokens_locked = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))

# Pydantic models remain the same...

# Pydantic models for API
class UserCreate(BaseModel):
    email: EmailStr
    phone_number: str
    student_id: str
    school_id: int
    display_name: str
    wallet_address: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    phone_number: str
    student_id: str
    school_id: int
    display_name: str
    wallet_address: str
    is_verified: bool
    is_content_creator: bool
    reputation_score: float
    tokens_earned: float
    tokens_locked: float
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class TokenData(BaseModel):
    email: Optional[str] = None