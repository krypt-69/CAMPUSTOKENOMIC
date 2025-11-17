# backend/app/utils/database.py - FIXED VERSION
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Database URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./campuscoin.db")

# Create engine
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    echo=True  # Show SQL for debugging
)

# SINGLE Base instance for the entire application
Base = declarative_base()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Create all database tables"""
    print("🔄 Creating database tables...")
    
    # Import ALL models to register them with Base
    from app.models.user import User
    from app.models.school import School  # This was missing!
    from app.models.burst import Burst
    from app.models.transaction import Transaction
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")
    
    # Verify tables
    db = SessionLocal()
    try:
        result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result]
        print(f"📊 Tables created: {tables}")
    finally:
        db.close()

def drop_tables():
    """Drop all tables"""
    Base.metadata.drop_all(bind=engine)
    print("🗑️ Tables dropped")