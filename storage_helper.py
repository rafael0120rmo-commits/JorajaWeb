from supabase import create_client
from config import Config
import os

# Initialize Supabase client
supabase = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)

def upload_file_to_supabase(file, bucket_name, file_path):
    """Upload file to Supabase Storage"""
    try:
        file_bytes = file.read()
        file.seek(0)  # Reset file pointer
        
        response = supabase.storage.from_(bucket_name).upload(
            file_path,
            file_bytes,
            file_options={"content-type": file.content_type}
        )
        return True
    except Exception as e:
        print(f"Error uploading to Supabase: {e}")
        return False

def get_public_url(bucket_name, file_path):
    """Get public URL for a file in Supabase Storage"""
    try:
        response = supabase.storage.from_(bucket_name).get_public_url(file_path)
        return response
    except Exception as e:
        print(f"Error getting public URL: {e}")
        return None

def delete_file_from_supabase(bucket_name, file_path):
    """Delete file from Supabase Storage"""
    try:
        supabase.storage.from_(bucket_name).remove([file_path])
        return True
    except Exception as e:
        print(f"Error deleting from Supabase: {e}")
        return False

def save_file_local_fallback(file, folder, filename):
    """Fallback: Save file locally (for development only)"""
    try:
        os.makedirs(folder, exist_ok=True)
        file_path = os.path.join(folder, filename)
        file.save(file_path)
        file.seek(0)
        return True
    except Exception as e:
        print(f"Error saving file locally: {e}")
        return False
