import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from utils.supabase_client import get_supabase_client
from utils.auth import require_auth

@require_auth(['admin', 'hr'])
def show():
    st.title("Admin Dashboard")
    
    supabase = get_supabase_client()
    
    # Get employee statistics
    employees_result = supabase.table('employees').select('*').execute()
    employees = employees_result.data if hasattr(employees_result, 'data') else []
    active_employees = [e for e in employees if e.get('status') == 'active']
    
    # Get leave statistics
    leave_requests_result = supabase.table('leave_requests') \
        .select('*') \
        .execute()
    leave_requests = leave_requests_result.data if hasattr(leave_requests_result, 'data') else []
    
    # Get attendance statistics
    today = datetime.now().strftime('%Y-%m-%d')
    attendance_result = supabase.table('attendance') \
        .select('*') \
        .eq('date', today) \
        .execute()
    attendance = attendance_result.data if hasattr(attendance_result, 'data') else []
    
    # Create metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Employees", len(employees))
    with col2:
        st.metric("Active Employees", len(active_employees))
    with col3:
        st.metric("On Leave Today", len([r for r in leave_requests 
                                       if r['start_date'] <= today and 
                                       r['end_date'] >= today and 
                                       r['status'] == 'approved']))
    
    # Create charts
    st.subheader("Department Distribution")
    if employees:
        dept_data = pd.DataFrame(employees)
        if 'department' in dept_data.columns:
            dept_counts = dept_data['department'].value_counts().reset_index()
            dept_counts.columns = ['Department', 'Count']
            fig = px.pie(dept_counts, values='Count', names='Department', 
                         title='Employees by Department')
            st.plotly_chart(fig, use_container_width=True)
    
    # Recent leave requests
    st.subheader("Recent Leave Requests")
    if leave_requests:
        leave_df = pd.DataFrame(leave_requests[-5:])  # Show 5 most recent
        st.dataframe(leave_df[['employee_id', 'start_date', 'end_date', 'status']])
    
    # Today's attendance
    st.subheader("Today's Attendance")
    if attendance:
        att_df = pd.DataFrame(attendance)
        st.dataframe(att_df[['employee_id', 'punch_in', 'punch_out', 'status']])

if __name__ == "__main__":
    show()
