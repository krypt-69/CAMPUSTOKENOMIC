# backend/app/routes/burst.py - COMPLETE VERSION
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import random

from app.utils.database import get_db
from app.middleware.auth import get_current_user
from app.models.burst import Burst, BurstCreate, BurstResponse
from app.models.user import User
from app.services.burst_scoring import BurstScoringService

router = APIRouter()
scoring_service = BurstScoringService()

@router.post("/", response_model=BurstResponse)
async def create_burst(
    burst_data: BurstCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new burst - COMPLETE VERSION"""
    
    # Validate user is a content creator
    if not current_user.is_content_creator:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only content creators can create bursts"
        )
    
    # Validate burst type
    valid_types = ["creative", "learning", "hustle", "community", "marketplace"]
    if burst_data.burst_type not in valid_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid burst type. Must be one of: {valid_types}"
        )
    
    # Create burst
    db_burst = Burst(
        creator_id=current_user.id,
        school_id=current_user.school_id,
        title=burst_data.title,
        description=burst_data.description,
        video_url=burst_data.video_url,
        burst_type=burst_data.burst_type,
        category=burst_data.category,
        scheduled_time=burst_data.scheduled_time,
        is_premium=burst_data.is_premium,
        tokens_staked=burst_data.tokens_staked,
        status="scheduled"
    )
    
    db.add(db_burst)
    db.commit()
    db.refresh(db_burst)
    
    return BurstResponse(
        id=db_burst.id,
        creator_id=db_burst.creator_id,
        school_id=db_burst.school_id,
        title=db_burst.title,
        description=db_burst.description,
        video_url=db_burst.video_url,
        burst_type=db_burst.burst_type,
        category=db_burst.category,
        burst_score=db_burst.burst_score,
        status=db_burst.status,
        scheduled_time=db_burst.scheduled_time,
        start_time=db_burst.start_time,
        end_time=db_burst.end_time,
        viewer_count=db_burst.viewer_count,
        total_reward=db_burst.total_reward,
        created_at=db_burst.created_at
    )

@router.get("/", response_model=List[BurstResponse])
async def get_bursts(
    school_id: Optional[int] = None,
    burst_type: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get bursts with filtering"""
    
    query = db.query(Burst)
    
    if school_id:
        query = query.filter(Burst.school_id == school_id)
    
    if burst_type:
        query = query.filter(Burst.burst_type == burst_type)
    
    if status:
        query = query.filter(Burst.status == status)
    
    bursts = query.order_by(Burst.scheduled_time.desc()).limit(limit).all()
    
    return [BurstResponse(
        id=burst.id,
        creator_id=burst.creator_id,
        school_id=burst.school_id,
        title=burst.title,
        description=burst.description,
        video_url=burst.video_url,
        burst_type=burst.burst_type,
        category=burst.category,
        burst_score=burst.burst_score,
        status=burst.status,
        scheduled_time=burst.scheduled_time,
        start_time=burst.start_time,
        end_time=burst.end_time,
        viewer_count=burst.viewer_count,
        total_reward=burst.total_reward,
        created_at=burst.created_at
    ) for burst in bursts]

@router.get("/live", response_model=List[BurstResponse])
async def get_live_bursts(db: Session = Depends(get_db)):
    """Get currently live bursts"""
    now = datetime.utcnow()
    
    live_bursts = db.query(Burst).filter(
        Burst.status == "live",
        Burst.start_time <= now,
        Burst.end_time >= now
    ).all()
    
    return live_bursts

@router.get("/upcoming", response_model=List[BurstResponse])
async def get_upcoming_bursts(db: Session = Depends(get_db)):
    """Get upcoming bursts"""
    now = datetime.utcnow()
    
    upcoming_bursts = db.query(Burst).filter(
        Burst.status == "scheduled",
        Burst.scheduled_time >= now
    ).order_by(Burst.scheduled_time.asc()).limit(10).all()
    
    return upcoming_bursts

@router.get("/{burst_id}", response_model=BurstResponse)
async def get_burst(burst_id: int, db: Session = Depends(get_db)):
    """Get a specific burst by ID"""
    
    burst = db.query(Burst).filter(Burst.id == burst_id).first()
    if not burst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Burst not found"
        )
    
    return BurstResponse(
        id=burst.id,
        creator_id=burst.creator_id,
        school_id=burst.school_id,
        title=burst.title,
        description=burst.description,
        video_url=burst.video_url,
        burst_type=burst.burst_type,
        category=burst.category,
        burst_score=burst.burst_score,
        status=burst.status,
        scheduled_time=burst.scheduled_time,
        start_time=burst.start_time,
        end_time=burst.end_time,
        viewer_count=burst.viewer_count,
        total_reward=burst.total_reward,
        created_at=burst.created_at
    )

@router.post("/{burst_id}/start")
async def start_burst(
    burst_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a burst (creator only)"""
    
    burst = db.query(Burst).filter(Burst.id == burst_id).first()
    if not burst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Burst not found"
        )
    
    # Check if user owns this burst
    if burst.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the burst creator can start it"
        )
    
    if burst.status != "scheduled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Burst can only be started from scheduled status"
        )
    
    # Set burst as live
    burst.status = "live"
    burst.start_time = datetime.utcnow()
    burst.end_time = burst.start_time + timedelta(minutes=burst.engagement_window)
    
    db.commit()
    
    return {"message": "Burst started successfully", "burst_id": burst_id}

@router.post("/{burst_id}/end")
async def end_burst(
    burst_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """End a burst and calculate rewards"""
    
    burst = db.query(Burst).filter(Burst.id == burst_id).first()
    if not burst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Burst not found"
        )
    
    # Check if user owns this burst
    if burst.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the burst creator can end it"
        )
    
    if burst.status != "live":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Burst is not live"
        )
    
    # Simulate engagement metrics (in real app, this would come from actual user interactions)
    burst.watch_time_percentage = random.uniform(50, 95)
    burst.completion_rate = random.uniform(40, 90)
    burst.replay_count = random.randint(5, 50)
    burst.comment_depth_score = random.uniform(30, 85)
    burst.purchase_rate = random.uniform(0, 20) if burst.burst_type == "hustle" else 0
    burst.viewer_count = random.randint(100, 1000)
    
    # Calculate burst score
    from app.services.burst_scoring import BurstMetrics
    metrics = BurstMetrics(
        watch_time_percentage=burst.watch_time_percentage,
        completion_rate=burst.completion_rate,
        replay_count=burst.replay_count,
        comment_depth_score=burst.comment_depth_score,
        purchase_rate=burst.purchase_rate,
        viewer_count=burst.viewer_count
    )
    
    burst_score = scoring_service.calculate_burst_score(metrics)
    burst.burst_score = burst_score
    
    # Calculate rewards
    rewards = scoring_service.calculate_rewards(
        burst_score, 
        [burst_score],  # In real app, compare with other bursts
        is_premium=burst.is_premium
    )
    
    burst.total_reward = rewards['total_reward']
    burst.immediate_payout = rewards['immediate_payout']
    burst.vested_amount = rewards['vested_amount']
    burst.status = "ended"
    burst.end_time = datetime.utcnow()
    
    # Update creator's tokens
    creator = db.query(User).filter(User.id == burst.creator_id).first()
    if creator:
        creator.tokens_earned += burst.immediate_payout
        creator.tokens_locked += burst.vested_amount
    
    db.commit()
    
    return {
        "message": "Burst ended successfully",
        "burst_id": burst_id,
        "burst_score": burst_score,
        "rewards": rewards
    }

@router.get("/{burst_id}/metrics")
async def get_burst_metrics(burst_id: int, db: Session = Depends(get_db)):
    """Get detailed metrics for a burst"""
    
    burst = db.query(Burst).filter(Burst.id == burst_id).first()
    if not burst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Burst not found"
        )
    
    metrics = {
        "watch_time_percentage": burst.watch_time_percentage,
        "completion_rate": burst.completion_rate,
        "replay_count": burst.replay_count,
        "comment_depth_score": burst.comment_depth_score,
        "purchase_rate": burst.purchase_rate,
        "viewer_count": burst.viewer_count,
        "burst_score": burst.burst_score,
        "total_reward": burst.total_reward
    }
    
    return metrics