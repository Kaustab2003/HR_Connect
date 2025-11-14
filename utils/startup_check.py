"""
Startup validation utilities for HR Connect Pro+
"""
import os
import sys
from typing import List, Tuple
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_environment_variables() -> Tuple[bool, List[str]]:
    """
    Check if all required environment variables are set.
    
    Returns:
        Tuple of (is_valid, list of missing variables)
    """
    required_vars = [
        'SUPABASE_URL',
        'SUPABASE_KEY',
        'JWT_SECRET_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or value.strip() == '':
            missing_vars.append(var)
    
    return len(missing_vars) == 0, missing_vars

def check_supabase_connection() -> Tuple[bool, str]:
    """
    Check if Supabase connection can be established.
    
    Returns:
        Tuple of (is_connected, error_message)
    """
    try:
        from .supabase_client import get_supabase_client
        supabase = get_supabase_client()
        
        # Try a simple query to test connection
        result = supabase.table('employees').select('id').limit(1).execute()
        return True, "Connection successful"
    except ValueError as e:
        return False, f"Configuration error: {str(e)}"
    except Exception as e:
        # Table might not exist yet, which is okay
        error_msg = str(e)
        if "relation" in error_msg.lower() or "does not exist" in error_msg.lower():
            return True, "Connection successful (tables not created yet)"
        return False, f"Connection error: {str(e)}"

def validate_configuration() -> bool:
    """
    Validate the application configuration on startup.
    
    Returns:
        bool: True if configuration is valid, False otherwise
    """
    print("=" * 60)
    print("HR Connect Pro+ - Startup Validation")
    print("=" * 60)
    
    # Check environment variables
    print("\n1. Checking environment variables...")
    is_valid, missing_vars = check_environment_variables()
    
    if not is_valid:
        print(f"   ❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("\n   Please set these variables in your .env file:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n   See .env.example for reference.")
        return False
    else:
        print("   ✅ All required environment variables are set")
    
    # Check Supabase connection
    print("\n2. Checking Supabase connection...")
    is_connected, message = check_supabase_connection()
    
    if not is_connected:
        print(f"   ❌ {message}")
        print("\n   Please check your Supabase configuration:")
        print("   - SUPABASE_URL should be your project URL")
        print("   - SUPABASE_KEY should be your anon/public key")
        return False
    else:
        print(f"   ✅ {message}")
    
    # Check database tables
    print("\n3. Checking database tables...")
    try:
        from .db_init import check_tables_exist
        existing, missing = check_tables_exist()
        
        if missing:
            print(f"   ⚠️  Missing tables: {', '.join(missing)}")
            print("   Please run the SQL from database_schema.sql in Supabase SQL Editor")
        else:
            print(f"   ✅ All required tables exist: {', '.join(existing)}")
    except Exception as e:
        print(f"   ⚠️  Could not check tables: {str(e)}")
    
    # Check storage bucket (optional)
    print("\n4. Checking storage bucket...")
    try:
        from .supabase_client import get_supabase_client
        supabase = get_supabase_client()
        bucket_name = os.getenv('SUPABASE_STORAGE_BUCKET', 'documents')
        
        try:
            supabase.storage.get_bucket(bucket_name)
            print(f"   ✅ Storage bucket '{bucket_name}' exists")
        except:
            print(f"   ⚠️  Storage bucket '{bucket_name}' does not exist")
            print("   You can create it in Supabase Dashboard > Storage")
    except Exception as e:
        print(f"   ⚠️  Could not check storage bucket: {str(e)}")
    
    print("\n" + "=" * 60)
    print("Startup validation complete!")
    print("=" * 60 + "\n")
    
    return True

if __name__ == "__main__":
    # Run validation when executed directly
    is_valid = validate_configuration()
    sys.exit(0 if is_valid else 1)

