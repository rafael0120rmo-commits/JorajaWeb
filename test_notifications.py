"""
Test script to check if notifications are working
"""
from app import app, db, Notification, User

with app.app_context():
    # Check if notification table exists
    try:
        count = Notification.query.count()
        print(f"Notification table exists with {count} notifications")
        
        # Show all notifications
        notifications = Notification.query.all()
        for notif in notifications:
            user = User.query.get(notif.user_id)
            print(f"  - User: {user.full_name if user else 'Unknown'}")
            print(f"    Message: {notif.message}")
            print(f"    Read: {notif.is_read}")
            print(f"    Time: {notif.timestamp}")
            print()
    except Exception as e:
        print(f"Error: {e}")
        print("Run: python add_notification_table.py")
