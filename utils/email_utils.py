import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader
import os

# Load environment variables
load_dotenv()

# Email configuration
SMTP_SERVER = os.getenv('SMTP_SERVER')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SMTP_USERNAME = os.getenv('SMTP_USERNAME')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
EMAIL_FROM = os.getenv('EMAIL_FROM', SMTP_USERNAME)

# Template environment
template_dir = os.path.join(os.path.dirname(__file__), 'templates')
if not os.path.exists(template_dir):
    os.makedirs(template_dir)
    
env = Environment(loader=FileSystemLoader(template_dir))

def send_email(to_email, subject, template_name, context=None, attachments=None):
    """
    Send an email using a template
    
    Args:
        to_email (str): Recipient email address
        subject (str): Email subject
        template_name (str): Name of the template file (without .html)
        context (dict): Variables to pass to the template
        attachments (list): List of file paths to attach
    """
    if context is None:
        context = {}
    
    # Load the template
    try:
        template = env.get_template(f"{template_name}.html")
        html_content = template.render(**context)
    except Exception as e:
        print(f"Error loading template: {e}")
        return False
    
    # Create message
    msg = MIMEMultipart()
    msg['From'] = EMAIL_FROM
    msg['To'] = to_email
    msg['Subject'] = subject
    
    # Attach HTML content
    msg.attach(MIMEText(html_content, 'html'))
    
    # Attach files if any
    if attachments:
        for file_path in attachments:
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(file_path))
                    part['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                    msg.attach(part)
    
    # Send email
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_welcome_email(employee_email, employee_name, temp_password):
    """Send welcome email to new employee"""
    subject = "Welcome to HR Connect Pro+"
    template_name = "welcome_email"
    
    context = {
        'employee_name': employee_name,
        'temp_password': temp_password,
        'login_url': os.getenv('APP_URL', 'http://localhost:8501')
    }
    
    return send_email(employee_email, subject, template_name, context)

def send_leave_approval_email(employee_email, employee_name, leave_request, is_approved=True):
    """Send leave approval/rejection email"""
    subject = f"Leave Request {'Approved' if is_approved else 'Rejected'}"
    template_name = "leave_approval"
    
    context = {
        'employee_name': employee_name,
        'is_approved': is_approved,
        'start_date': leave_request['start_date'],
        'end_date': leave_request['end_date'],
        'days': leave_request['days'],
        'reason': leave_request.get('reason', 'N/A'),
        'status': 'approved' if is_approved else 'rejected',
        'comments': leave_request.get('comments', 'N/A')
    }
    
    return send_email(employee_email, subject, template_name, context)

def send_document_expiry_reminder(employee_email, employee_name, documents):
    """Send document expiry reminder email"""
    subject = "Important: Document(s) Expiring Soon"
    template_name = "document_expiry"
    
    context = {
        'employee_name': employee_name,
        'documents': documents  # List of {doc_name, expiry_date, days_until_expiry}
    }
    
    return send_email(employee_email, subject, template_name, context)

def send_payslip_email(employee_email, employee_name, month, year, payslip_path):
    """Send payslip email with attachment"""
    subject = f"Your Payslip for {month}/{year}"
    template_name = "payslip"
    
    context = {
        'employee_name': employee_name,
        'month': month,
        'year': year
    }
    
    return send_email(
        employee_email, 
        subject, 
        template_name, 
        context, 
        attachments=[payslip_path] if os.path.exists(payslip_path) else None
    )
