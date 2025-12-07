import sqlite3

try:
    conn = sqlite3.connect('instance/joraja.db')
    cursor = conn.cursor()
    cursor.execute('ALTER TABLE user ADD COLUMN rejection_reason TEXT')
    conn.commit()
    conn.close()
    print("Successfully added rejection_reason column to user table")
except Exception as e:
    print(f"Column might already exist or error occurred: {e}")
