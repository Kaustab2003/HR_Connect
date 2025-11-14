from .supabase_client import supabase
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_tables():
    """
    Create all necessary tables in the database.
    
    NOTE: This function is a placeholder. In Supabase, tables should be created
    using the SQL Editor in the Supabase Dashboard. Please run the SQL from
    database_schema.sql file in your Supabase SQL Editor.
    
    Alternatively, you can use Supabase migrations or the Supabase CLI.
    """
    print("=" * 60)
    print("DATABASE SETUP INSTRUCTIONS")
    print("=" * 60)
    print("\nSupabase doesn't support raw SQL execution through the Python client.")
    print("Please follow these steps to set up your database:\n")
    print("1. Go to your Supabase Dashboard")
    print("2. Navigate to SQL Editor")
    print("3. Run the SQL from database_schema.sql file")
    print("4. Alternatively, use Supabase CLI: supabase db reset\n")
    print("=" * 60)
    print("\nThe database_schema.sql file contains all the necessary table creation scripts.")
    print("After creating the tables, you can use create_admin_user() to create the admin user.")
    
def check_tables_exist():
    """Check if required tables exist in the database."""
    required_tables = ['employees', 'leave_requests', 'attendance', 'documents', 'expenses']
    existing_tables = []
    missing_tables = []
    
    for table in required_tables:
        try:
            result = supabase.table(table).select('*').limit(1).execute()
            existing_tables.append(table)
        except Exception as e:
            missing_tables.append(table)
    
    return existing_tables, missing_tables

def create_admin_user():
    """Create an admin user if none exists."""
    try:
        admin_email = os.getenv("ADMIN_EMAIL", "admin@hrconnect.com")
        admin_password = os.getenv("ADMIN_PASSWORD", "Admin@123")
        
        # Check if admin user already exists
        result = supabase.table('employees') \
            .select('*') \
            .eq('email', admin_email) \
            .execute()
        
        if not result.data:
            # Create auth user
            auth_response = supabase.auth.sign_up({
                "email": admin_email,
                "password": admin_password
            })
            
            if not auth_response.user:
                raise Exception("Failed to create auth user")
            
            # Create employee record
            employee_data = {
                "id": auth_response.user.id,
                "name": "Admin User",
                "email": admin_email,
                "role": "admin",
                "department": "Administration",
                "designation": "System Administrator",
                "join_date": "2023-01-01",
                "total_leaves": 30,
                "remaining_leaves": 30,
                "salary": 0,
                "status": "active"
            }
            
            supabase.table('employees').insert(employee_data).execute()
            print("Admin user created successfully!")
        else:
            print("Admin user already exists.")
            
    except Exception as e:
        print(f"Error creating admin user: {str(e)}")
        raise

if __name__ == "__main__":
    print("Checking database setup...")
    existing, missing = check_tables_exist()
    
    if missing:
        print(f"\n⚠️  Missing tables: {', '.join(missing)}")
        print("Please create the tables using database_schema.sql in Supabase SQL Editor.")
        create_tables()
    else:
        print(f"\n✅ All required tables exist: {', '.join(existing)}")
        print("Creating admin user...")
        try:
            create_admin_user()
            print("Database initialization complete!")
        except Exception as e:
            print(f"Error creating admin user: {str(e)}")
