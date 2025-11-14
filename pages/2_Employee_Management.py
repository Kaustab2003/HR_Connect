import streamlit as st
import pandas as pd
from utils.supabase_client import get_supabase_client
from utils.auth import require_auth

def show_employee_form(employee=None):
    """Display employee form for add/edit"""
    is_edit = employee is not None
    
    with st.form(key='employee_form'):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name", value=employee.get('name', '') if is_edit else '')
            email = st.text_input("Email", value=employee.get('email', '') if is_edit else '')
            department = st.text_input("Department", value=employee.get('department', '') if is_edit else '')
            designation = st.text_input("Designation", value=employee.get('designation', '') if is_edit else '')
        
        with col2:
            join_date = st.date_input("Join Date", value=pd.to_datetime(employee.get('join_date')) if is_edit and employee.get('join_date') else None)
            salary = st.number_input("Monthly Salary", min_value=0, value=int(employee.get('salary', 0)) if is_edit else 0)
            status = st.selectbox("Status", ["active", "on_notice", "left"], 
                                index=["active", "on_notice", "left"].index(employee.get('status', 'active')) 
                                if is_edit else 0)
            role = st.selectbox("Role", ["employee", "hr", "admin"], 
                              index=["employee", "hr", "admin"].index(employee.get('role', 'employee')) 
                              if is_edit else 0)
        
        # Only show password field for new employees
        if not is_edit:
            password = st.text_input("Temporary Password", type="password")
        
        submitted = st.form_submit_button("Save" if is_edit else "Add Employee")
        
        if submitted:
            return {
                'name': name,
                'email': email,
                'department': department,
                'designation': designation,
                'join_date': join_date.strftime('%Y-%m-%d') if join_date else None,
                'salary': float(salary),
                'status': status,
                'role': role,
                'password': password if not is_edit else None
            }
    return None

@require_auth(['admin', 'hr'])
def show():
    st.title("Employee Management")
    
    supabase = get_supabase_client()
    
    # Add new employee button
    if st.button("➕ Add New Employee"):
        st.session_state.show_add_form = True
    
    # Show add employee form if needed
    if st.session_state.get('show_add_form', False):
        st.subheader("Add New Employee")
        employee_data = show_employee_form()
        
        if employee_data:
            try:
                # Create auth user first
                auth_response = supabase.auth.sign_up({
                    "email": employee_data['email'],
                    "password": employee_data['password']
                })
                
                if auth_response and hasattr(auth_response, 'user') and auth_response.user:
                    # Create employee record
                    employee_record = {
                        'id': auth_response.user.id,
                        'name': employee_data['name'],
                        'email': employee_data['email'],
                        'department': employee_data['department'],
                        'designation': employee_data['designation'],
                        'join_date': employee_data['join_date'],
                        'salary': employee_data['salary'],
                        'status': employee_data['status'],
                        'role': employee_data['role']
                    }
                    
                    supabase.table('employees').insert(employee_record).execute()
                    st.success("Employee added successfully!")
                    st.session_state.show_add_form = False
                    st.rerun()
                else:
                    st.error("Failed to create user account. Please check the email and password.")
                
            except Exception as e:
                st.error(f"Error adding employee: {str(e)}")
    
    # Display all employees in a table
    st.subheader("Employee Directory")
    employees_result = supabase.table('employees').select('*').execute()
    employees = employees_result.data if hasattr(employees_result, 'data') else []
    
    if employees:
        df = pd.DataFrame(employees)
        
        # Filter by status
        status_filter = st.selectbox("Filter by Status", 
                                   ["All"] + list(df['status'].unique()))
        
        if status_filter != "All":
            df = df[df['status'] == status_filter]
        
        # Display the table
        st.dataframe(
            df[['name', 'email', 'department', 'designation', 'status', 'role']],
            use_container_width=True,
            column_config={
                "name": "Name",
                "email": "Email",
                "department": "Department",
                "designation": "Designation",
                "status": "Status",
                "role": "Role"
            }
        )
    else:
        st.info("No employees found.")

if __name__ == "__main__":
    show()
