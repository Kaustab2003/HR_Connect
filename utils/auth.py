from typing import Optional, Dict, Any
from .supabase_client import supabase, get_supabase_client
from jose import JWTError, jwt
from datetime import datetime, timedelta
import streamlit as st
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# JWT Configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    """Verify JWT token and return payload if valid."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

def login_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    """Authenticate user with email and password."""
    try:
        if not email or not password:
            return None
            
        # Normalize email
        email = email.strip().lower()
        
        # First, check if user exists in the employees table
        try:
            user_data_result = supabase.table('employees') \
                .select('*') \
                .eq('email', email) \
                .execute()
                
            # Check if we got any data back
            user_data = None
            if hasattr(user_data_result, 'data') and user_data_result.data:
                if isinstance(user_data_result.data, list):
                    user_data = user_data_result.data[0] if len(user_data_result.data) > 0 else None
                elif isinstance(user_data_result.data, dict):
                    user_data = user_data_result.data
                    
            # If user doesn't exist in employees table, create them
            if not user_data:
                new_user_data = {
                    'email': email,
                    'name': email.split('@')[0].replace('.', ' ').title(),
                    'role': 'admin' if email == 'admin@hrconnect.com' else 'employee',
                    'department': 'Administration',
                    'designation': 'System Administrator' if email == 'admin@hrconnect.com' else 'Employee',
                    'join_date': 'now()',
                    'total_leaves': 30,
                    'used_leaves': 0,
                    'remaining_leaves': 30,
                    'status': 'active'
                }
                
                try:
                    # Use service role to bypass RLS
                    from .supabase_client import create_client
                    service_key = os.getenv('SUPABASE_SERVICE_KEY')
                    if not service_key:
                        service_key = os.getenv('SUPABASE_KEY')
                        
                    if not service_key:
                        print("Error: No service key found in environment variables")
                        return None
                        
                    service_supabase = create_client(os.getenv('SUPABASE_URL'), service_key)
                    
                    # Use upsert to handle potential race conditions
                    insert_result = service_supabase.table('employees') \
                        .upsert(new_user_data, on_conflict='email') \
                        .execute()
                        
                    if hasattr(insert_result, 'data') and insert_result.data:
                        user_data = insert_result.data[0] if isinstance(insert_result.data, list) else insert_result.data
                    
                except Exception as insert_error:
                    # If it's a duplicate key error, try to fetch the user again
                    if 'duplicate key' in str(insert_error).lower():
                        user_data_result = supabase.table('employees') \
                            .select('*') \
                            .eq('email', email) \
                            .execute()
                            
                        if hasattr(user_data_result, 'data') and user_data_result.data:
                            if isinstance(user_data_result.data, list) and len(user_data_result.data) > 0:
                                user_data = user_data_result.data[0]
                    else:
                        print(f"Error creating user: {str(insert_error)}")
                        return None
                        
        except Exception as e:
            print(f"Error checking for existing user: {str(e)}")
            return None
            
        # Now authenticate with Supabase
        try:
            response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            
            if not response or not hasattr(response, 'user') or not response.user:
                return None
                
        except Exception as auth_error:
            print(f"Authentication error: {str(auth_error)}")
            return None
        
        # If we get here, authentication was successful
        if not user_data:
            print("No user data available after authentication attempt")
            return None
        
        # Check if user is active
        if user_data.get('status') != 'active':
            print(f"User {email} is not active")
            return None
            
        # Create session data
        try:
            user = {
                'id': user_data.get('id'),
                'email': email,
                'name': user_data.get('name', email.split('@')[0]),
                'role': user_data.get('role', 'employee'),
                'department': user_data.get('department', ''),
                'token': response.session.access_token if hasattr(response, 'session') and response.session else None
            }
            
            # Store in session
            st.session_state.user = user
            return user
            
        except Exception as e:
            print(f"Error creating user session: {str(e)}")
            return None
        
    except Exception as e:
        # Log error but don't expose details to user
        error_msg = str(e).lower()
        if 'invalid' in error_msg or 'credentials' in error_msg or 'password' in error_msg:
            # These are expected errors for invalid credentials
            return None
        # For other errors, log them but still return None for security
        print(f"Login error: {str(e)}")
        return None

def logout_user() -> None:
    """Log out the current user."""
    if 'user' in st.session_state:
        try:
            supabase.auth.sign_out()
        except:
            pass
    st.session_state.clear()

def get_current_user() -> Optional[Dict[str, Any]]:
    """Get the current authenticated user from session."""
    return st.session_state.get('user')

def has_role(required_roles) -> bool:
    """Check if current user has any of the required roles."""
    user = get_current_user()
    if not user:
        return False
    if isinstance(required_roles, str):
        required_roles = [required_roles]
    return user.get('role') in required_roles

def require_auth(required_roles=None):
    """Decorator to protect routes that require authentication."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                st.warning("Please log in to access this page.")
                return
                
            if required_roles and not has_role(required_roles):
                st.error("You don't have permission to access this page.")
                return
                
            return func(*args, **kwargs)
        return wrapper
    return decorator
