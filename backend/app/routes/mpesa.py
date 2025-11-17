# backend/app/routes/mpesa.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/test")
async def mpesa_test():
    return {"message": "M-Pesa routes working"}

@router.post("/deposit")
async def mpesa_deposit():
    return {"message": "M-Pesa deposit endpoint"}

@router.post("/withdraw")
async def mpesa_withdraw():
    return {"message": "M-Pesa withdrawal endpoint"}