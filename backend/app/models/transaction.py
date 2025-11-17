# backend/app/models/transaction.py - FIXED
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from pydantic import BaseModel
from datetime import datetime

# Import the shared Base
from app.utils.database import Base

class Transaction(Base):
    __tablename__ = "transactions"
    # ... rest of the class remains the same
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    school_id = Column(Integer, nullable=False)
    transaction_type = Column(String(50), nullable=False)  # deposit, withdrawal, reward, purchase
    amount = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False)  # KES, KUCOIN, USDT, etc.
    status = Column(String(20), default="pending")  # pending, completed, failed
    transaction_hash = Column(String(66))  # Blockchain transaction hash
    mpesa_reference = Column(String(50))  # M-Pesa transaction reference
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class TransactionCreate(BaseModel):
    transaction_type: str
    amount: float
    currency: str
    description: str

class TransactionResponse(BaseModel):
    id: int
    user_id: int
    transaction_type: str
    amount: float
    currency: str
    status: str
    transaction_hash: str
    mpesa_reference: str
    description: str
    created_at: datetime
    
    class Config:
        from_attributes = True
