#!/usr/bin/env python3
"""
Test script to verify PostgreSQL database connection
"""

import psycopg2
import os
import sys
from pathlib import Path

# Ensure repo root is on sys.path so `backend.config` resolves whether run from root or backend/
THIS_FILE = Path(__file__).resolve()
BACKEND_DIR = THIS_FILE.parents[1]
REPO_ROOT = BACKEND_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.config import DATABASE_URL

def test_db_connection():
    """Test the database connection"""
    try:
        print("🔌 Testing PostgreSQL connection...")
        print(f"Connection string: {DATABASE_URL}")
        
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        # Test basic query
        cur.execute("SELECT version();")
        version = cur.fetchone()[0]
        print(f"✅ Connected successfully!")
        print(f"PostgreSQL version: {version}")
        
        # Check if facts table exists
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'facts'
            );
        """)
        table_exists = cur.fetchone()[0]
        
        if table_exists:
            print("✅ 'facts' table exists")
            
            # Count rows
            cur.execute("SELECT COUNT(*) FROM facts;")
            row_count = cur.fetchone()[0]
            print(f"📊 Facts table has {row_count} rows")
        else:
            print("⚠️  'facts' table does not exist yet")
            print("   You may need to run your data ingestion scripts first")
        
        cur.close()
        conn.close()
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Connection failed: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure PostgreSQL is running")
        print("2. Check if the port 5432 is available")
        print("3. Verify username/password are correct")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    test_db_connection()


