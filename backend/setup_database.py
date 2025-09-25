"""
Database Setup Script
Run this ONCE to create all tables
"""

import sys
import os

# Ensure backend is in path
sys.path.insert(0, os.path.dirname(__file__))

from app import app, db

print("Setting up database...")
print("-" * 50)

with app.app_context():
    # Drop existing tables
    print("Dropping old tables...")
    db.drop_all()
    
    # Create new tables
    print("Creating tables...")
    db.create_all()
    
    print("-" * 50)
    print("✅ Database setup complete!")
    print("\nTables created:")
    print("  - user")
    print("  - analysis")
    print("\nYou can now run: python app.py")