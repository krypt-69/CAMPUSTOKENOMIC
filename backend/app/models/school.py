# backend/app/models/school.py - VERIFY THIS IS CORRECT
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from pydantic import BaseModel

# Import the shared Base - MAKE SURE THIS LINE IS CORRECT
from app.utils.database import Base

class School(Base):
    __tablename__ = "schools"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    code = Column(String(10), unique=True, nullable=False)
    token_symbol = Column(String(10), unique=True, nullable=False)
    token_address = Column(String(42), nullable=True)
    total_supply = Column(Float, default=1000000.0)
    circulating_supply = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class SchoolCreate(BaseModel):
    name: str
    code: str
    token_symbol: str

class SchoolResponse(BaseModel):
    id: int
    name: str
    code: str
    token_symbol: str
    token_address: str
    total_supply: float
    circulating_supply: float
    
    class Config:
        from_attributes = True