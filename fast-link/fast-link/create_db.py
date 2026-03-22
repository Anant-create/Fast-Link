"""
Run this file ONE TIME to create the database tables.
Command: python create_db.py
"""
from app import app, db

with app.app_context():
    db.create_all()
    print("✅ Database tables created successfully!")
    print("👉 Now run: flask run")
