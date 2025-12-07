import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # Base configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'supersecretkey'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Supabase Configuration - Use environment variables
    SUPABASE_URL = os.environ.get('SUPABASE_URL') or 'https://fgfidtzywhghgvkmkugb.supabase.co'
    SUPABASE_KEY = os.environ.get('SUPABASE_KEY') or 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZnZmlkdHp5d2hnaGd2a21rdWdiIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjUwNjE5NTksImV4cCI6MjA4MDYzNzk1OX0.wMM4bmMf4LOyZkM8ATIDy9gWV4XNsbKwwgHkneUVdoc'

    # Database - Fix for Render PostgreSQL compatibility
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL and DATABASE_URL.startswith('postgres://'):
        DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_DATABASE_URI = DATABASE_URL or 'sqlite:///joraja.db'
    
    # Use Supabase Storage for file uploads (production)
    USE_SUPABASE_STORAGE = os.environ.get('USE_SUPABASE_STORAGE', 'True').lower() == 'true'

    # Allowed file extensions
    ALLOWED_ID_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'doc', 'docx'}
    ALLOWED_RESUME_EXTENSIONS = {'pdf', 'doc', 'docx', 'png', 'jpg', 'jpeg'}
