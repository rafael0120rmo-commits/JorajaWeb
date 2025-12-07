"""
Migration script to add notification table
Run this once to update your existing database
"""
from app import app, db
from sqlalchemy import text

with app.app_context():
    try:
        # Create the notification table
        db.session.execute(text('''
            CREATE TABLE IF NOT EXISTS notification (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                application_id INTEGER,
                message TEXT NOT NULL,
                is_read BOOLEAN DEFAULT 0,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user (id),
                FOREIGN KEY (application_id) REFERENCES job_application (id)
            )
        '''))
        db.session.commit()
        print("Successfully created notification table")
    except Exception as e:
        print(f"Error: {e}")
