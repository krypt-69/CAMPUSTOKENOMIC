# backend/app/models/burst.py - FIXED
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

# Import the shared Base
from app.utils.database import Base

class Burst(Base):
    __tablename__ = "bursts"
    # ... rest of the class remains the same
    
    id = Column(Integer, primary_key=True, index=True)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    school_id = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    video_url = Column(Text, nullable=False)
    thumbnail_url = Column(Text)
    burst_type = Column(String(50), nullable=False)  # creative, learning, hustle, community
    category = Column(String(100))  # specific category within type
    
    # Engagement metrics (calculated after burst ends)
    watch_time_percentage = Column(Float, default=0.0)
    completion_rate = Column(Float, default=0.0)
    replay_count = Column(Integer, default=0)
    comment_depth_score = Column(Float, default=0.0)
    purchase_rate = Column(Float, default=0.0)
    burst_score = Column(Float, default=0.0)
    viewer_count = Column(Integer, default=0)
    
    # Timing
    scheduled_time = Column(DateTime(timezone=True), nullable=False)
    start_time = Column(DateTime(timezone=True))
    end_time = Column(DateTime(timezone=True))
    engagement_window = Column(Integer, default=45)  # minutes
    
    # Status
    status = Column(String(20), default="scheduled")  # scheduled, live, ended, cancelled
    is_premium = Column(Boolean, default=False)
    tokens_staked = Column(Float, default=0.0)  # For premium bursts
    
    # Rewards
    base_reward = Column(Float, default=50.0)
    pool_allocation = Column(Float, default=0.0)
    total_reward = Column(Float, default=0.0)
    immediate_payout = Column(Float, default=0.0)
    vested_amount = Column(Float, default=0.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    creator = relationship("User")

# Pydantic models
class BurstCreate(BaseModel):
    title: str
    description: Optional[str] = None
    video_url: str
    burst_type: str
    category: Optional[str] = None
    scheduled_time: datetime
    is_premium: bool = False
    tokens_staked: float = 0.0

class BurstResponse(BaseModel):
    id: int
    creator_id: int
    school_id: int
    title: str
    description: Optional[str]
    video_url: str
    burst_type: str
    category: Optional[str]
    burst_score: float
    status: str
    scheduled_time: datetime
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    viewer_count: int
    total_reward: float
    created_at: datetime
    
    class Config:
        from_attributes = True

class BurstMetrics(BaseModel):
    watch_time_percentage: float
    completion_rate: float  
    replay_count: int
    comment_depth_score: float
    purchase_rate: float
    viewer_count: int
