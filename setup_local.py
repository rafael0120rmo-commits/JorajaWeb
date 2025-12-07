"""
Local Development Setup Script
Run this once to set up your local development environment
"""

import os
import secrets

def create_env_file():
    """Create .env file if it doesn't exist"""
    if os.path.exists('.env'):
        print("✓ .env file already exists")
        return
    
    print("Creating .env file...")
    
    # Generate a random secret key
    secret_key = secrets.token_hex(32)
    
    env_content = f"""# Flask Configuration
SECRET_KEY={secret_key}

# Supabase Configuration
SUPABASE_URL=https://fgfidtzywhghgvkmkugb.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZnZmlkdHp5d2hnaGd2a21rdWdiIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjUwNjE5NTksImV4cCI6MjA4MDYzNzk1OX0.wMM4bmMf4LOyZkM8ATIDy9gWV4XNsbKwwgHkneUVdoc

# Database (leave empty for SQLite)
DATABASE_URL=

# Storage Mode (False for local development)
USE_SUPABASE_STORAGE=False
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✓ .env file created successfully")

def create_upload_folders():
    """Create local upload folders for development"""
    folders = [
        'static/uploads',
        'static/uploads/ids',
        'static/uploads/resumes',
        'static/uploads/photos',
        'static/uploads/chat',
        'static/uploads/locations'
    ]
    
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
    
    print("✓ Upload folders created")

def main():
    print("=" * 50)
    print("Joraja Web - Local Development Setup")
    print("=" * 50)
    print()
    
    create_env_file()
    create_upload_folders()
    
    print()
    print("=" * 50)
    print("Setup Complete!")
    print("=" * 50)
    print()
    print("Next steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the app: python app.py")
    print("3. Open browser: http://localhost:5000")
    print()
    print("For production deployment, see DEPLOYMENT_GUIDE.md")
    print()

if __name__ == '__main__':
    main()
