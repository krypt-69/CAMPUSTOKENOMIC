# backend/app/main.py
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
#from medels.user import user
from app.utils.database import get_db, create_tables, drop_tables

# Import routers
from app.routes import burst, auth, wallet, mpesa
from app.utils.database import create_tables
create_tables()
# Create database tables
#drop_tables()
print('deleting database')
#create_tables()

app = FastAPI(
    title="CampusCoin API",
    description="Student-Powered Digital Economy Backend",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(burst.router, prefix="/api/burst", tags=["bursts"])
app.include_router(wallet.router, prefix="/api/wallet", tags=["wallet"])
app.include_router(mpesa.router, prefix="/api/mpesa", tags=["mpesa"])

@app.get("/")
async def root():
    return {
        "message": "🚀 CampusCoin API is running!",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

# Fix the health check in app/main.py - replace the health_check function:
# Update the health check in backend/app/main.py
@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    try:
        # Test database connection - FIXED VERSION
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy", 
            "service": "campuscoin-api",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "campuscoin-api", 
            "database": "disconnected",
            "error": str(e)
        }
@app.get("/api/status")
async def api_status():
    return {
        "service": "CampusCoin Backend",
        "status": "operational",
        "version": "1.0.0",
        "features": [
            "Burst Content Platform",
            "Token Economy",
            "M-Pesa Integration",
            "Blockchain Wallet"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )