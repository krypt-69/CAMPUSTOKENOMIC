# backend/app/routes/wallet.py - COMPLETE VERSION
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.utils.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.transaction import Transaction, TransactionResponse
from app.models.school import School

router = APIRouter()

@router.get("/balance")
async def get_wallet_balance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's token balance"""
    
    school = db.query(School).filter(School.id == current_user.school_id).first()
    
    return {
        "available_balance": current_user.tokens_earned - current_user.tokens_locked,
        "tokens_earned": current_user.tokens_earned,
        "tokens_locked": current_user.tokens_locked,
        "school_token": school.token_symbol if school else "UNKNOWN",
        "wallet_address": current_user.wallet_address
    }

@router.get("/transactions", response_model=List[TransactionResponse])
async def get_transactions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's transaction history"""
    
    transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id
    ).order_by(Transaction.created_at.desc()).limit(50).all()
    
    return transactions

@router.post("/transfer")
async def transfer_tokens(
    recipient_email: str,
    amount: float,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Transfer tokens to another user"""
    
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    
    available_balance = current_user.tokens_earned - current_user.tokens_locked
    if amount > available_balance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient balance"
        )
    
    # Find recipient
    recipient = db.query(User).filter(User.email == recipient_email).first()
    if not recipient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found"
        )
    
    if recipient.school_id != current_user.school_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only transfer to users in the same school"
        )
    
    # Update balances
    current_user.tokens_earned -= amount
    recipient.tokens_earned += amount
    
    # Record transaction
    transaction = Transaction(
        user_id=current_user.id,
        school_id=current_user.school_id,
        transaction_type="transfer",
        amount=amount,
        currency="TOKEN",  # School token
        status="completed",
        description=f"Transfer to {recipient.email}"
    )
    
    db.add(transaction)
    db.commit()
    
    return {
        "message": "Transfer successful",
        "amount": amount,
        "recipient": recipient.email,
        "new_balance": current_user.tokens_earned - current_user.tokens_locked
    }

@router.get("/schools")
async def get_school_tokens(db: Session = Depends(get_db)):
    """Get all school tokens"""
    
    schools = db.query(School).all()
    
    return [{
        "id": school.id,
        "name": school.name,
        "code": school.code,
        "token_symbol": school.token_symbol,
        "total_supply": school.total_supply,
        "circulating_supply": school.circulating_supply
    } for school in schools]