"""
Create Database Tables
Run this once to initialize the database
"""

from app import app, db

print("Creating database tables...")

with app.app_context():
    # Drop all tables (clean slate)
    db.drop_all()
    print("✅ Dropped old tables")
    
    # Create all tables
    db.create_all()
    print("✅ Created new tables")

print("\nDatabase ready! Tables created:")
print("- user")
print("- analysis")