"""
Add verification_code column to existing database
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'resume_analyzer.db')

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Add verification_code column
    cursor.execute("ALTER TABLE user ADD COLUMN verification_code VARCHAR(6)")
    conn.commit()
    print("✅ verification_code column added successfully")
    
except sqlite3.OperationalError as e:
    if "duplicate column" in str(e).lower():
        print("✅ Column already exists")
    else:
        print(f"❌ Error: {e}")
finally:
    conn.close()