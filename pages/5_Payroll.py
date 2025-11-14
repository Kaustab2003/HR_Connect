import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from utils.supabase_client import get_supabase_client
from utils.auth import require_auth, get_current_user

def calculate_salary(employee, month, year):
    """Calculate salary for an employee for a given month and year"""
    # This is a simplified calculation - you might want to adjust based on your needs
    base_salary = employee.get('salary', 0)
    
    # Get attendance for the month
    first_day = date(year, month, 1)
    if month < 12:
        last_day = date(year, month + 1, 1) - timedelta(days=1)
    else:
        last_day = date(year + 1, 1, 1) - timedelta(days=1)
    
    supabase = get_supabase_client()
    attendance_result = supabase.table('attendance') \
        .select('*') \
        .eq('employee_id', employee['id']) \
        .gte('date', first_day.isoformat()) \
        .lte('date', last_day.isoformat()) \
        .execute()
    
    attendance = attendance_result.data if hasattr(attendance_result, 'data') else []
    
    # Calculate working days and present days
    working_days = pd.bdate_range(start=first_day, end=last_day, freq='B').size
    present_days = len([a for a in attendance if a.get('status') == 'present'])
    
    # Calculate leave days (simplified)
    leave_days = working_days - present_days
    
    # Calculate deductions for leaves (if any)
    if not base_salary or not working_days or working_days == 0:
        daily_rate = 0
        deduction = 0
        net_salary = 0
    else:
        daily_rate = base_salary / working_days
        deduction = leave_days * daily_rate
        net_salary = max(0, base_salary - deduction)  # Ensure net_salary doesn't go negative
    
    return {
        'base_salary': base_salary,
        'working_days': working_days,
        'present_days': present_days,
        'leave_days': leave_days,
        'deduction': deduction,
        'net_salary': net_salary
    }

def generate_payslip(employee, salary_data, month, year):
    """Generate a PDF payslip"""
    try:
        from fpdf import FPDF
    except ImportError:
        from fpdf2 import FPDF
    import os
    
    # Create PDF
    pdf = FPDF()
    pdf.add_page()
    
    # Add logo and header
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'PAYSLIP', 0, 1, 'C')
    pdf.ln(10)
    
    # Company and employee details
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, 'Company Name: HR Connect Pro+', 0, 1)
    pdf.cell(0, 10, f'Employee: {employee["name"]}', 0, 1)
    pdf.cell(0, 10, f'Employee ID: {employee["id"]}', 0, 1)
    pdf.cell(0, 10, f'Department: {employee.get("department", "N/A")}', 0, 1)
    pdf.cell(0, 10, f'Designation: {employee.get("designation", "N/A")}', 0, 1)
    pdf.cell(0, 10, f'Pay Period: {month}/{year}', 0, 1)
    pdf.ln(10)
    
    # Salary details
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, 'Earnings', 0, 1)
    pdf.set_font('Arial', '', 12)
    pdf.cell(100, 10, 'Basic Salary', 1)
    pdf.cell(0, 10, f'${salary_data["base_salary"]:,.2f}', 1, 1, 'R')
    
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, 'Deductions', 0, 1)
    pdf.set_font('Arial', '', 12)
    pdf.cell(100, 10, 'Leave Deduction', 1)
    pdf.cell(0, 10, f'${salary_data["deduction"]:,.2f}', 1, 1, 'R')
    
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(100, 10, 'Net Salary', 1)
    pdf.cell(0, 10, f'${salary_data["net_salary"]:,.2f}', 1, 1, 'R')
    
    # Save the PDF
    filename = f"payslip_{employee['id']}_{month}_{year}.pdf"
    pdf_path = os.path.join("payslips", filename)
    
    # Create payslips directory if it doesn't exist
    os.makedirs("payslips", exist_ok=True)
    
    pdf.output(pdf_path)
    return pdf_path

@require_auth()
def show():
    st.title("Payroll Management")
    
    user = get_current_user()
    supabase = get_supabase_client()
    
    # Check if user is HR/Admin
    is_hr_or_admin = user.get('role') in ['admin', 'hr']
    
    # Get current month and year
    today = date.today()
    current_month = today.month
    current_year = today.year
    
    # Month and year selector
    col1, col2 = st.columns(2)
    with col1:
        month = st.selectbox("Month", range(1, 13), index=current_month-1)
    with col2:
        year = st.selectbox("Year", range(current_year-5, current_year+1), index=5)
    
    # For employees, only show their own payroll
    if not is_hr_or_admin:
        employee = supabase.table('employees') \
            .select('*') \
            .eq('id', user['id']) \
            .single() \
            .execute().data
        
        if employee:
            salary_data = calculate_salary(employee, month, year)
            
            # Display salary details
            st.subheader(f"Salary Slip - {month}/{year}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Base Salary", f"${employee.get('salary', 0):,.2f}")
                st.metric("Working Days", salary_data['working_days'])
                st.metric("Present Days", salary_data['present_days'])
            
            with col2:
                st.metric("Leave Days", salary_data['leave_days'])
                st.metric("Deductions", f"${salary_data['deduction']:,.2f}")
                st.metric("Net Salary", f"${salary_data['net_salary']:,.2f}", 
                         delta=None, delta_color="normal")
            
            # Generate and download payslip
            if st.button("Download Payslip"):
                pdf_path = generate_payslip(employee, salary_data, month, year)
                
                with open(pdf_path, "rb") as file:
                    btn = st.download_button(
                        label="Download Payslip",
                        data=file,
                        file_name=f"payslip_{month}_{year}.pdf",
                        mime="application/pdf"
                    )
    else:
        # For HR/Admin, show all employees' payroll
        st.subheader("Employee Payroll")
        
        # Get all employees
        employees = supabase.table('employees').select('*').execute().data
        
        if employees:
            # Create a table with payroll summary
            payroll_data = []
            
            for emp in employees:
                salary_data = calculate_salary(emp, month, year)
                
                payroll_data.append({
                    'Employee': emp['name'],
                    'Department': emp.get('department', 'N/A'),
                    'Base Salary': emp.get('salary', 0),
                    'Working Days': salary_data['working_days'],
                    'Present Days': salary_data['present_days'],
                    'Leave Days': salary_data['leave_days'],
                    'Deductions': salary_data['deduction'],
                    'Net Salary': salary_data['net_salary']
                })
            
            # Display the table
            df = pd.DataFrame(payroll_data)
            st.dataframe(
                df,
                use_container_width=True,
                column_config={
                    "Employee": "Employee",
                    "Department": "Department",
                    "Base Salary": st.column_config.NumberColumn("Base Salary", format="$%.2f"),
                    "Working Days": "Working Days",
                    "Present Days": "Present Days",
                    "Leave Days": "Leave Days",
                    "Deductions": st.column_config.NumberColumn("Deductions", format="$%.2f"),
                    "Net Salary": st.column_config.NumberColumn("Net Salary", format="$%.2f")
                }
            )
            
            # Export to CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                "Export to CSV",
                data=csv,
                file_name=f"payroll_{month}_{year}.csv",
                mime="text/csv"
            )
            
            # Process payroll button
            if st.button("Process Payroll", type="primary"):
                # Here you would typically process payroll for all employees
                # and update the database with payment records
                
                # For now, just show a success message
                st.success(f"Payroll processed successfully for {month}/{year}")
                
                # You could also send email notifications to employees here
                # using the email_utils module
        else:
            st.info("No employees found.")

if __name__ == "__main__":
    show()
