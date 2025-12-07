"""
Setup Verification Script
Run this to verify your configuration before deployment
"""

import os
from dotenv import load_dotenv

load_dotenv()

def check_env_vars():
    """Check if required environment variables are set"""
    print("Checking environment variables...")
    print("-" * 50)
    
    required_vars = {
        'SECRET_KEY': 'Flask secret key',
        'SUPABASE_URL': 'Supabase project URL',
        'SUPABASE_KEY': 'Supabase anon key',
    }
    
    optional_vars = {
        'DATABASE_URL': 'Database URL (optional for local)',
        'USE_SUPABASE_STORAGE': 'Storage mode (True/False)',
    }
    
    all_good = True
    
    # Check required variables
    for var, description in required_vars.items():
        value = os.environ.get(var)
        if value:
            # Mask sensitive values
            if 'KEY' in var or 'URL' in var:
                display_value = value[:20] + '...' if len(value) > 20 else value
            else:
                display_value = value
            print(f"✓ {var}: {display_value}")
        else:
            print(f"✗ {var}: NOT SET ({description})")
            all_good = False
    
    print()
    
    # Check optional variables
    for var, description in optional_vars.items():
        value = os.environ.get(var)
        if value:
            print(f"✓ {var}: {value}")
        else:
            print(f"○ {var}: Not set ({description})")
    
    print("-" * 50)
    return all_good

def check_files():
    """Check if required files exist"""
    print("\nChecking required files...")
    print("-" * 50)
    
    required_files = [
        'app.py',
        'config.py',
        'storage_helper.py',
        'requirements.txt',
        'Procfile',
        'runtime.txt',
        '.gitignore',
    ]
    
    all_good = True
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file}")
        else:
            print(f"✗ {file} - MISSING")
            all_good = False
    
    print("-" * 50)
    return all_good

def check_supabase_connection():
    """Test Supabase connection"""
    print("\nTesting Supabase connection...")
    print("-" * 50)
    
    try:
        from supabase import create_client
        from config import Config
        
        supabase = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
        
        # Try to list buckets
        buckets = supabase.storage.list_buckets()
        
        print(f"✓ Connected to Supabase successfully")
        print(f"✓ Found {len(buckets)} storage buckets")
        
        required_buckets = ['ids', 'resumes', 'photos', 'chat', 'locations']
        existing_buckets = [b['name'] for b in buckets]
        
        print("\nBucket status:")
        for bucket in required_buckets:
            if bucket in existing_buckets:
                print(f"  ✓ {bucket}")
            else:
                print(f"  ✗ {bucket} - NOT FOUND (create in Supabase)")
        
        print("-" * 50)
        return True
        
    except Exception as e:
        print(f"✗ Supabase connection failed: {str(e)}")
        print("-" * 50)
        return False

def check_database():
    """Check database configuration"""
    print("\nChecking database configuration...")
    print("-" * 50)
    
    try:
        from config import Config
        
        db_url = Config.SQLALCHEMY_DATABASE_URI
        
        if 'sqlite' in db_url:
            print("✓ Using SQLite (local development)")
        elif 'postgresql' in db_url:
            print("✓ Using PostgreSQL (production)")
        else:
            print(f"○ Database: {db_url}")
        
        print("-" * 50)
        return True
        
    except Exception as e:
        print(f"✗ Database check failed: {str(e)}")
        print("-" * 50)
        return False

def main():
    print("=" * 50)
    print("Joraja Web - Setup Verification")
    print("=" * 50)
    print()
    
    results = []
    
    results.append(("Environment Variables", check_env_vars()))
    results.append(("Required Files", check_files()))
    results.append(("Database Config", check_database()))
    results.append(("Supabase Connection", check_supabase_connection()))
    
    print("\n" + "=" * 50)
    print("Verification Summary")
    print("=" * 50)
    
    for name, status in results:
        status_icon = "✓" if status else "✗"
        print(f"{status_icon} {name}")
    
    print("=" * 50)
    
    if all(status for _, status in results):
        print("\n✓ All checks passed! Ready for deployment.")
        print("\nNext steps:")
        print("1. Review DEPLOYMENT_CHECKLIST.md")
        print("2. Set up Render web service")
        print("3. Configure environment variables on Render")
        print("4. Deploy!")
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        print("\nFor help, see:")
        print("- README.md for setup instructions")
        print("- DEPLOYMENT_GUIDE.md for deployment steps")
    
    print()

if __name__ == '__main__':
    main()
