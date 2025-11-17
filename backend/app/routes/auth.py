# backend/app/routes/auth.py - SIMPLIFIED VERSION FOR TESTING
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import timedelta
#from app.models.user import user


from app.utils.database import get_db
from app.utils.auth import (
    verify_password, 
    get_password_hash, 
    create_access_token,
    generate_verification_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter()

# Simple request models
class UserRegister(BaseModel):
    email: str
    password: str
    display_name: str
    school_id: int = 1

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

@router.post("/register", response_model=dict)
async def register_user(user_data: UserRegister, db: Session = Depends(get_db)):
    """Register a new user - SIMPLIFIED"""
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    
    db_user = User(
        email=user_data.email,
        display_name=user_data.display_name,
        school_id=user_data.school_id,
        hashed_password=hashed_password,
        phone_number="+254700000000",  # Default
        student_id="TEST001",  # Default
        wallet_address="0x0000000000000000000000000000000000000000"  # Default
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return {
        "message": "User registered successfully",
        "user_id": db_user.id,
        "email": db_user.email
    }

@router.post("/login", response_model=TokenResponse)
async def login_user(login_data: UserLogin, db: Session = Depends(get_db)):
    """Login user and return JWT token"""
    
    # Find user by email
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer"
    )

@router.get("/me", response_model=dict)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "display_name": current_user.display_name,
        "school_id": current_user.school_id,
        "is_verified": current_user.is_verified
    }

@router.get("/schools")
async def get_schools():
    """Get available schools for registration"""
    return {
        1: {"name": "Kenyatta University", "code": "KU", "token": "KUCOIN"},
        2: {"name": "University of Nairobi", "code": "UON", "token": "UONCOIN"},
        3: {"name": "Strathmore University", "code": "STRATH", "token": "STRATHCOIN"}
    }
@router.get("/test")
async def auth_test():
    return {"message": "Auth routes working", "status": "active"}