import streamlit as st
from utils.supabase_client import get_supabase_client
from utils.auth import login_user, get_current_user, logout_user
import os
import importlib.util
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import page modules using importlib to handle numeric prefixes in filenames
def import_page_module(module_name):
    """Import a page module by name."""
    spec = importlib.util.spec_from_file_location(
        module_name,
        f"pages/{module_name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# Import all page modules
admin_dashboard = import_page_module("1_Admin_Dashboard")
employee_management = import_page_module("2_Employee_Management")
leave_management = import_page_module("3_Leave_Management")
attendance = import_page_module("4_Attendance")
payroll = import_page_module("5_Payroll")
documents = import_page_module("6_Documents")

# Page configuration
st.set_page_config(
    page_title="HR Connect Pro+",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user' not in st.session_state:
    st.session_state.user = None

def main():
    if not st.session_state.authenticated:
        show_login()
    else:
        show_sidebar()
        show_main_content()

def show_login():
    st.title("HR Connect Pro+ 🔐")
    st.write("Please log in to continue")
    
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    
    if st.button("Login"):
        user = login_user(email, password)
        if user:
            st.session_state.authenticated = True
            st.session_state.user = user
            st.rerun()
        else:
            st.error("Invalid credentials. Please try again.")
    
    st.write("Don't have an account? Contact your HR administrator.")

def show_sidebar():
    with st.sidebar:
        st.title(f"👋 {st.session_state.user.get('email', 'User')}")
        st.write(f"Role: {st.session_state.user.get('role', 'Employee')}")
        
        if st.button("Logout"):
            logout_user()
            st.session_state.authenticated = False
            st.session_state.user = None
            st.rerun()
        
        st.markdown("---")
        
        # Navigation
        if st.session_state.user.get('role') in ['admin', 'hr']:
            page = st.radio(
                "Navigation",
                ["Dashboard", "Employees", "Leave Management", "Attendance", "Payroll", "Documents", "Reports"],
                index=0
            )
        else:
            page = st.radio(
                "Navigation",
                ["Dashboard", "My Leave", "Attendance", "Documents", "Payroll"],
                index=0
            )
        
        st.session_state.current_page = page

def show_main_content():
    st.title(f"HR Connect Pro+ - {st.session_state.current_page}")
    
    # Role-based page routing
    if st.session_state.user.get('role') in ['admin', 'hr']:
        if st.session_state.current_page == "Dashboard":
            show_admin_dashboard()
        elif st.session_state.current_page == "Employees":
            show_employee_management()
        elif st.session_state.current_page == "Leave Management":
            show_leave_management()
        elif st.session_state.current_page == "Attendance":
            show_attendance()
        elif st.session_state.current_page == "Payroll":
            show_payroll()
        elif st.session_state.current_page == "Documents":
            show_my_documents()
        elif st.session_state.current_page == "Reports":
            show_reports()
    else:
        if st.session_state.current_page == "Dashboard":
            show_employee_dashboard()
        elif st.session_state.current_page == "My Leave":
            show_my_leave()
        elif st.session_state.current_page == "Attendance":
            show_my_attendance()
        elif st.session_state.current_page == "Documents":
            show_my_documents()
        elif st.session_state.current_page == "Payroll":
            show_payroll()

# Page components - import from page modules
def show_admin_dashboard():
    admin_dashboard.show()

def show_employee_management():
    employee_management.show()

def show_leave_management():
    leave_management.show()

def show_attendance():
    attendance.show()

def show_payroll():
    payroll.show()

def show_reports():
    # Reports can use payroll or create a separate reports page
    st.header("Reports & Analytics")
    st.info("Reports feature coming soon. You can view payroll reports in the Payroll section.")

def show_employee_dashboard():
    # For employees, show a simple dashboard
    st.header("My Dashboard")
    user = get_current_user()
    supabase = get_supabase_client()
    
    # Get employee data
    try:
        employee_data = supabase.table('employees') \
            .select('*') \
            .eq('id', user['id']) \
            .single() \
            .execute()
        
        if employee_data.data:
            emp = employee_data.data
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Leave Balance", f"{emp.get('remaining_leaves', 0)} days")
            with col2:
                st.metric("Used Leaves", f"{emp.get('used_leaves', 0)} days")
            with col3:
                st.metric("Total Leaves", f"{emp.get('total_leaves', 20)} days")
    except:
        st.info("Welcome to your dashboard. Use the navigation to access different features.")

def show_my_leave():
    leave_management.show()

def show_my_attendance():
    attendance.show()

def show_my_documents():
    documents.show()

if __name__ == "__main__":
    main()
