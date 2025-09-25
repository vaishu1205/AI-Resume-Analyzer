import sqlite3
import os

# Use absolute path
DB_PATH = os.path.join(os.path.dirname(__file__), 'resume_analyzer.db')
print(f"Looking for database at: {DB_PATH}")

if not os.path.exists(DB_PATH):
    print(f"ERROR: Database file not found at {DB_PATH}")
    exit()

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("=" * 60)
print("AI RESUME ANALYZER - DATABASE VIEWER")
print("=" * 60)

# Check tables
print("\nTables in database:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print([table[0] for table in tables])

# View Users
print("\nUSERS:")
print("-" * 60)
try:
    cursor.execute("SELECT id, email, full_name, is_verified FROM user")
    users = cursor.fetchall()
    if users:
        for user in users:
            print(f"ID: {user[0]}, Email: {user[1]}, Name: {user[2]}, Verified: {user[3]}")
    else:
        print("No users found.")
except sqlite3.OperationalError as e:
    print(f"Error: {e}")

conn.close()