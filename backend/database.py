# backend/database.py
import os
import sqlite3

def create_database():
    print("🗃️ Creating CampusCoin database...")
    
    # Remove old database
    if os.path.exists("campuscoin.db"):
        os.remove("campuscoin.db")
        print("✅ Old database removed")
    
    # Create new database with ALL tables
    conn = sqlite3.connect('campuscoin.db')
    cursor = conn.cursor()
    
    # Create ALL tables including schools
    cursor.executescript('''
        CREATE TABLE schools (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) UNIQUE NOT NULL,
            code VARCHAR(10) UNIQUE NOT NULL,
            token_symbol VARCHAR(10) UNIQUE NOT NULL,
            token_address VARCHAR(42),
            total_supply FLOAT DEFAULT 1000000.0,
            circulating_supply FLOAT DEFAULT 0.0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email VARCHAR(255) UNIQUE NOT NULL,
            phone_number VARCHAR(20),
            student_id VARCHAR(50),
            school_id INTEGER NOT NULL,
            wallet_address VARCHAR(42),
            display_name VARCHAR(100) NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            is_verified BOOLEAN DEFAULT 0,
            verification_token VARCHAR(100),
            profile_picture TEXT,
            is_content_creator BOOLEAN DEFAULT 0,
            reputation_score FLOAT DEFAULT 0.0,
            tokens_earned FLOAT DEFAULT 0.0,
            tokens_locked FLOAT DEFAULT 0.0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME,
            last_login DATETIME
        );

        CREATE TABLE bursts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            creator_id INTEGER NOT NULL,
            school_id INTEGER NOT NULL,
            title VARCHAR(200) NOT NULL,
            description TEXT,
            video_url TEXT NOT NULL,
            thumbnail_url TEXT,
            burst_type VARCHAR(50) NOT NULL,
            category VARCHAR(100),
            watch_time_percentage FLOAT DEFAULT 0.0,
            completion_rate FLOAT DEFAULT 0.0,
            replay_count INTEGER DEFAULT 0,
            comment_depth_score FLOAT DEFAULT 0.0,
            purchase_rate FLOAT DEFAULT 0.0,
            burst_score FLOAT DEFAULT 0.0,
            viewer_count INTEGER DEFAULT 0,
            scheduled_time DATETIME NOT NULL,
            start_time DATETIME,
            end_time DATETIME,
            engagement_window INTEGER DEFAULT 45,
            status VARCHAR(20) DEFAULT 'scheduled',
            is_premium BOOLEAN DEFAULT 0,
            tokens_staked FLOAT DEFAULT 0.0,
            base_reward FLOAT DEFAULT 50.0,
            pool_allocation FLOAT DEFAULT 0.0,
            total_reward FLOAT DEFAULT 0.0,
            immediate_payout FLOAT DEFAULT 0.0,
            vested_amount FLOAT DEFAULT 0.0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(creator_id) REFERENCES users(id)
        );

        CREATE TABLE transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            school_id INTEGER NOT NULL,
            transaction_type VARCHAR(50) NOT NULL,
            amount FLOAT NOT NULL,
            currency VARCHAR(10) NOT NULL,
            status VARCHAR(20) DEFAULT 'pending',
            transaction_hash VARCHAR(66),
            mpesa_reference VARCHAR(50),
            description TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        -- Insert sample schools
        INSERT INTO schools (name, code, token_symbol) VALUES 
        ('Kenyatta University', 'KU', 'KUCOIN'),
        ('University of Nairobi', 'UON', 'UONCOIN'),
        ('Strathmore University', 'STRATH', 'STRATHCOIN'),
        ('Mount Kenya University', 'MKU', 'MKUCOIN'),
        ('Jomo Kenyatta University', 'JKUAT', 'JKUATCOIN');
    ''')
    
    conn.commit()
    
    # Verify all tables were created
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"📊 Tables created: {tables}")
    
    # Verify schools were inserted
    cursor.execute("SELECT COUNT(*) FROM schools;")
    school_count = cursor.fetchone()[0]
    print(f"🎓 Schools inserted: {school_count}")
    
    conn.close()
    print("🎉 Database created successfully!")

if __name__ == "__main__":
    create_database()