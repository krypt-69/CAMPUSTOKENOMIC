# backend/testdatabase.py
from app.utils.database import SessionLocal, engine
from sqlalchemy import text

def test_database():
    print("🔍 Testing CampusCoin Database...")
    
    # Check connection
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Database connection successful")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return
    
    # Check tables
    db = SessionLocal()
    try:
        result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [row[0] for row in result]
        print(f"📊 Tables found: {tables}")
        
        if not tables:
            print("❌ No tables found!")
            return
        
        # Check each table
        for table in tables:
            if table == 'sqlite_sequence':  # Skip SQLite internal table
                continue
            count_result = db.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = count_result.scalar()
            print(f"   {table}: {count} rows")
            
    except Exception as e:
        print(f"❌ Error checking tables: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_database()