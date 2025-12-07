"""
Migration script to add is_viewed column to job_application table
Run this once to update your existing database
"""
from app import app, db
from sqlalchemy import text

with app.app_context():
    try:
        db.session.execute(text('ALTER TABLE job_application ADD COLUMN is_viewed BOOLEAN DEFAULT 0'))
        db.session.commit()
        print("Successfully added is_viewed column to job_application table")
    except Exception as e:
        print(f"Column may already exist or error: {e}")
