import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from utils.supabase_client import get_supabase_client
from utils.auth import require_auth, get_current_user

# Initialize Supabase client
supabase = get_supabase_client()

def calculate_working_days(start_date, end_date):
    """Calculate working days between two dates (excludes weekends)"""
    days = []
    current = start_date
    while current <= end_date:
        if current.weekday() < 5:  # Monday to Friday
            days.append(current)
        current += timedelta(days=1)
    return len(days)

def show_leave_request_form(employee_id, employee_data):
    """Display form to request leave"""
    with st.form(key='leave_request_form'):
        st.subheader("New Leave Request")
        
        # Form fields
        leave_types = ['Annual', 'Sick', 'Personal', 'Maternity', 'Paternity', 'Unpaid']
        leave_type = st.selectbox("Leave Type", leave_types)
        
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", min_value=datetime.now().date())
        with col2:
            end_date = st.date_input("End Date", min_value=datetime.now().date())
            
        reason = st.text_area("Reason for Leave")
        contact_info = st.text_input("Emergency Contact Information")
        
        # Calculate leave days
        if start_date and end_date:
            if end_date < start_date:
                st.error("End date cannot be before start date")
            else:
                total_days = calculate_working_days(start_date, end_date)
                st.info(f"Total working days requested: {total_days} days")
                
                # Check available leave balance
                if leave_type.lower() in ['annual', 'sick']:
                    remaining_leave = employee_data.get('remaining_leaves', 0)
                    if total_days > remaining_leave:
                        st.warning(f"Warning: You only have {remaining_leave} days remaining")
        
        # Submit button
        submitted = st.form_submit_button("Submit Leave Request")
        
        if submitted:
            try:
                leave_data = {
                    'employee_id': employee_id,
                    'employee_name': employee_data.get('name'),
                    'employee_email': employee_data.get('email'),
                    'leave_type': leave_type,
                    'start_date': start_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'days_requested': total_days,
                    'reason': reason,
                    'contact_info': contact_info,
                    'status': 'pending',
                    'requested_at': datetime.utcnow().isoformat()
                }
                
                # Insert leave request
                response = supabase.table('leave_requests').insert(leave_data).execute()
                
                if hasattr(response, 'data'):
                    st.success("Leave request submitted successfully!")
                    st.balloons()
                else:
                    st.error("Failed to submit leave request. Please try again.")
                    
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

def show_leave_balance(employee_data):
    """Display employee's leave balance"""
    st.subheader("Your Leave Balance")
    
    # Create a simple table for leave balance
    leave_data = {
        'Leave Type': ['Annual', 'Sick', 'Personal'],
        'Total Days': [employee_data.get('total_leaves', 30), 10, 5],
        'Used': [employee_data.get('used_leaves', 0), 0, 0],
        'Remaining': [employee_data.get('remaining_leaves', 30), 10, 5]
    }
    
    df = pd.DataFrame(leave_data)
    st.dataframe(df, hide_index=True, use_container_width=True)

def show_leave_history(employee_id):
    """Display employee's leave history"""
    st.subheader("Your Leave History")
    
    try:
        # Fetch leave requests for the employee
        response = supabase.table('leave_requests') \
            .select('*') \
            .eq('employee_id', employee_id) \
            .order('requested_at', desc=True) \
            .execute()
        
        if hasattr(response, 'data') and response.data:
            # Convert to DataFrame for better display
            df = pd.DataFrame(response.data)
            
            # Format dates
            if not df.empty:
                df['requested_at'] = pd.to_datetime(df['requested_at']).dt.strftime('%Y-%m-%d %H:%M')
                df['start_date'] = pd.to_datetime(df['start_date']).dt.strftime('%Y-%m-%d')
                df['end_date'] = pd.to_datetime(df['end_date']).dt.strftime('%Y-%m-%d')
                
                # Reorder columns
                df = df[['leave_type', 'start_date', 'end_date', 'days_requested', 
                         'status', 'reason', 'requested_at']]
                
                # Display as table
                st.dataframe(df, hide_index=True, use_container_width=True)
            else:
                st.info("No leave history found.")
        else:
            st.info("No leave history found.")
            
    except Exception as e:
        st.error(f"Error fetching leave history: {str(e)}")

@require_auth(required_roles=['admin', 'employee'])
def show():
    """Main function to display the leave management page"""
    try:
        st.title("Leave Management")
        
        # Get current user
        user = get_current_user()
        if not user:
            st.error("User not authenticated. Please log in again.")
            return
            
        user_email = user.get('email')
        if not user_email:
            st.error("User email not found in session.")
            return
        
        # Get employee data
        try:
            response = supabase.table('employees') \
                .select('*') \
                .eq('email', user_email) \
                .execute()
            
            # Check if we got data in the expected format
            if not hasattr(response, 'data') or not response.data:
                st.error("No employee data found. Please contact your administrator.")
                st.stop()
                
            employee = response.data[0]  # Get first record
            employee_id = employee.get('id')
            
            if not employee_id:
                st.error("Employee ID not found. Please contact your administrator.")
                return
                
        except Exception as e:
            st.error(f"Error fetching employee data: {str(e)}")
            st.stop()
        
        # Create tabs for different sections
        tab1, tab2, tab3 = st.tabs(["Request Leave", "Leave Balance", "Leave History"])
        
        with tab1:
            show_leave_request_form(employee_id, employee)
            
        with tab2:
            show_leave_balance(employee)
            
        with tab3:
            show_leave_history(employee_id)
            
    except Exception as e:
        st.error(f"An unexpected error occurred: {str(e)}")
        st.stop()

if __name__ == "__main__":
    # The decorator will handle authentication
    show()