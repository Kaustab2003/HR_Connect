"""
Validation utilities for HR Connect Pro+
"""
import re
from datetime import datetime, date
from typing import Optional, Tuple

def validate_email(email: str) -> bool:
    """Validate email address format."""
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip().lower()))

def validate_password(password: str) -> Tuple[bool, str]:
    """
    Validate password strength.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not password:
        return False, "Password is required"
    
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is valid"

def validate_date_range(start_date: date, end_date: date) -> Tuple[bool, str]:
    """Validate that end_date is after start_date."""
    if end_date < start_date:
        return False, "End date must be after start date"
    return True, "Date range is valid"

def validate_leave_days(days: int, max_days: int = 30) -> Tuple[bool, str]:
    """Validate number of leave days."""
    if days <= 0:
        return False, "Leave days must be greater than 0"
    if days > max_days:
        return False, f"Leave days cannot exceed {max_days} days"
    return True, "Leave days are valid"

def validate_salary(salary: float) -> Tuple[bool, str]:
    """Validate salary amount."""
    if salary < 0:
        return False, "Salary cannot be negative"
    if salary > 10000000:  # 10 million
        return False, "Salary seems unusually high. Please verify."
    return True, "Salary is valid"

def validate_phone_number(phone: str) -> bool:
    """Validate phone number format."""
    if not phone:
        return False
    # Remove common characters
    phone = re.sub(r'[\s\-\(\)]', '', phone)
    # Check if it's digits only and has reasonable length
    return phone.isdigit() and 10 <= len(phone) <= 15

def validate_file_extension(filename: str, allowed_extensions: list) -> bool:
    """Validate file extension."""
    if not filename:
        return False
    ext = '.' + filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return ext in [ext.lower() for ext in allowed_extensions]

def validate_file_size(file_size: int, max_size_mb: int = 10) -> Tuple[bool, str]:
    """Validate file size."""
    max_size_bytes = max_size_mb * 1024 * 1024
    if file_size > max_size_bytes:
        return False, f"File size exceeds maximum allowed size of {max_size_mb}MB"
    return True, "File size is valid"

def sanitize_input(text: str, max_length: int = 1000) -> str:
    """Sanitize user input."""
    if not text:
        return ""
    # Remove leading/trailing whitespace
    text = text.strip()
    # Limit length
    if len(text) > max_length:
        text = text[:max_length]
    # Remove potentially dangerous characters
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    return text

def validate_employee_data(data: dict) -> Tuple[bool, list]:
    """
    Validate employee data.
    
    Returns:
        Tuple of (is_valid, list of errors)
    """
    errors = []
    
    # Validate name
    if not data.get('name') or len(data.get('name', '').strip()) < 2:
        errors.append("Name must be at least 2 characters long")
    
    # Validate email
    if not validate_email(data.get('email', '')):
        errors.append("Invalid email address")
    
    # Validate department
    if not data.get('department') or len(data.get('department', '').strip()) < 2:
        errors.append("Department is required")
    
    # Validate designation
    if not data.get('designation') or len(data.get('designation', '').strip()) < 2:
        errors.append("Designation is required")
    
    # Validate join date
    if not data.get('join_date'):
        errors.append("Join date is required")
    else:
        try:
            join_date = datetime.strptime(data.get('join_date'), '%Y-%m-%d').date()
            if join_date > date.today():
                errors.append("Join date cannot be in the future")
        except:
            errors.append("Invalid join date format")
    
    # Validate salary
    salary = data.get('salary', 0)
    is_valid, error_msg = validate_salary(salary)
    if not is_valid:
        errors.append(error_msg)
    
    # Validate role
    valid_roles = ['employee', 'hr', 'admin']
    if data.get('role') not in valid_roles:
        errors.append(f"Role must be one of: {', '.join(valid_roles)}")
    
    # Validate status
    valid_statuses = ['active', 'on_notice', 'left']
    if data.get('status') not in valid_statuses:
        errors.append(f"Status must be one of: {', '.join(valid_statuses)}")
    
    return len(errors) == 0, errors

