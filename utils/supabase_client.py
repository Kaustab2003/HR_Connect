import os
from dotenv import load_dotenv
from supabase import create_client, Client
from typing import Optional, Dict, Any, Union, List
import json

# Load environment variables
load_dotenv()

# Initialize Supabase clients
url: str = os.getenv("SUPABASE_URL")
key: str = os.getenv("SUPABASE_KEY")
service_role_key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not url or not key:
    raise ValueError("Missing Supabase URL or Key. Please check your .env file.")

# Initialize the default client
try:
    supabase: Client = create_client(url, key)
    # Initialize service role client if service role key is available
    supabase_admin: Optional[Client] = None
    if service_role_key:
        supabase_admin = create_client(url, service_role_key)
        # Set a header to identify service role requests
        supabase_admin.postgrest.auth(service_role_key)
except Exception as e:
    raise Exception(f"Failed to initialize Supabase client: {str(e)}")

def get_supabase_client(use_admin: bool = False) -> Client:
    """
    Return the appropriate Supabase client.
    
    Args:
        use_admin: If True, returns a client with service role key (bypasses RLS)
    """
    if use_admin:
        if not supabase_admin:
            raise ValueError("Service role key not configured. Please set SUPABASE_SERVICE_ROLE_KEY in .env")
        return supabase_admin
    return supabase

def get_table(table_name: str, use_admin: bool = False):
    """
    Helper function to get a Supabase table reference.
    
    Args:
        table_name: Name of the table
        use_admin: If True, uses admin client to bypass RLS
    """
    client = get_supabase_client(use_admin=use_admin)
    return client.table(table_name)

def execute_rpc(
    function_name: str, 
    params: Dict[str, Any], 
    use_admin: bool = False
) -> Dict[str, Any]:
    """
    Execute a stored procedure (RPC) in Supabase.
    
    Args:
        function_name: Name of the stored procedure
        params: Dictionary of parameters to pass to the function
        use_admin: If True, uses admin client to bypass RLS
    """
    client = get_supabase_client(use_admin=use_admin)
    try:
        result = client.rpc(function_name, params).execute()
        if hasattr(result, 'data'):
            return result.data
        return result
    except Exception as e:
        error_msg = str(e)
        try:
            # Try to extract error details if available
            error_data = json.loads(str(e).split('\n')[-1])
            error_msg = error_data.get('message', error_msg)
        except:
            pass
        raise Exception(f"RPC call failed: {error_msg}")
