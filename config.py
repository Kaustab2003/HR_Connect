"""
Configuration settings for HR Connect Pro+
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import timedelta

# Load environment variables from .env file
load_dotenv()

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Application Settings
APP_NAME = os.getenv("APP_NAME", "HR Connect Pro+")
APP_URL = os.getenv("APP_URL", "http://localhost:8501")
DEFAULT_TIMEZONE = os.getenv("DEFAULT_TIMEZONE", "Asia/Kolkata")
DEFAULT_LOCALE = os.getenv("DEFAULT_LOCALE", "en_IN")
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_STORAGE_BUCKET = os.getenv("SUPABASE_STORAGE_BUCKET", "documents")

# JWT Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
PASSWORD_RESET_EXPIRE_HOURS = int(os.getenv("PASSWORD_RESET_EXPIRE_HOURS", "24"))

# Admin User
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@hrconnect.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@123")
ADMIN_NAME = os.getenv("ADMIN_NAME", "System Administrator")

# Email Configuration
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
SMTP_USE_SSL = os.getenv("SMTP_USE_SSL", "false").lower() == "true"
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
EMAIL_FROM = os.getenv("EMAIL_FROM", "noreply@hrconnect.com")
EMAIL_FROM_NAME = os.getenv("EMAIL_FROM_NAME", APP_NAME)

# Leave Settings
DEFAULT_ANNUAL_LEAVES = int(os.getenv("DEFAULT_ANNUAL_LEAVES", "20"))
MAX_LEAVE_DAYS = int(os.getenv("MAX_LEAVE_DAYS", "30"))
LEAVE_NOTICE_DAYS = int(os.getenv("LEAVE_NOTICE_DAYS", "7"))

# Document Settings
MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
ALLOWED_FILE_TYPES = os.getenv("ALLOWED_FILE_TYPES", ".pdf,.doc,.docx,.xls,.xlsx,.jpg,.jpeg,.png").split(",")
DOCUMENT_EXPIRY_REMINDER_DAYS = int(os.getenv("DOCUMENT_EXPIRY_REMINDER_DAYS", "30"))

# Attendance Settings
WORK_START_TIME = os.getenv("WORK_START_TIME", "09:00")
WORK_END_TIME = os.getenv("WORK_END_TIME", "18:00")
LATE_THRESHOLD_MINUTES = int(os.getenv("LATE_THRESHOLD_MINUTES", "15"))
EARLY_LEAVE_THRESHOLD_MINUTES = int(os.getenv("EARLY_LEAVE_THRESHOLD_MINUTES", "60"))

# Office Location Settings (for attendance radius check)
OFFICE_LATITUDE = os.getenv("OFFICE_LATITUDE")  # e.g., "28.6139" (New Delhi)
OFFICE_LONGITUDE = os.getenv("OFFICE_LONGITUDE")  # e.g., "77.2090" (New Delhi)
ATTENDANCE_RADIUS_KM = float(os.getenv("ATTENDANCE_RADIUS_KM", "1.0"))  # 1 km default radius
ENABLE_LOCATION_VERIFICATION = os.getenv("ENABLE_LOCATION_VERIFICATION", "false").lower() == "true"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.path.join(BASE_DIR, os.getenv("LOG_FILE", "logs/app.log"))

# Create logs directory if it doesn't exist
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# Feature Flags
FEATURE_EMAIL_NOTIFICATIONS = os.getenv("FEATURE_EMAIL_NOTIFICATIONS", "true").lower() == "true"
FEATURE_SLACK_NOTIFICATIONS = os.getenv("FEATURE_SLACK_NOTIFICATIONS", "false").lower() == "true"
FEATURE_2FA = os.getenv("FEATURE_2FA", "false").lower() == "true"

# External Integrations
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
SENTRY_DSN = os.getenv("SENTRY_DSN")

# Rate Limiting
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
RATE_LIMIT_PERIOD_SECONDS = int(os.getenv("RATE_LIMIT_PERIOD_SECONDS", "60"))

# Backup Settings
BACKUP_ENABLED = os.getenv("BACKUP_ENABLED", "true").lower() == "true"
BACKUP_CRON_SCHEDULE = os.getenv("BACKUP_CRON_SCHEDULE", "0 2 * * *")
BACKUP_RETENTION_DAYS = int(os.getenv("BACKUP_RETENTION_DAYS", "30"))

# JWT Token Configuration
JWT_TOKEN_CONFIG = {
    "ACCESS_TOKEN_EXPIRE_MINUTES": JWT_ACCESS_TOKEN_EXPIRE_MINUTES,
    "REFRESH_TOKEN_EXPIRE_DAYS": 30,
    "ALGORITHM": JWT_ALGORITHM,
    "SECRET_KEY": JWT_SECRET_KEY,
}

# CORS Configuration
CORS_ORIGINS = [
    "http://localhost:8501",
    "http://127.0.0.1:8501",
    APP_URL,
]

# Database Tables
DB_TABLES = {
    "USERS": "employees",
    "LEAVE_REQUESTS": "leave_requests",
    "ATTENDANCE": "attendance",
    "DOCUMENTS": "documents",
    "EXPENSES": "expenses",
}

# Email Templates
EMAIL_TEMPLATES = {
    "WELCOME": "welcome_email.html",
    "PASSWORD_RESET": "password_reset.html",
    "LEAVE_APPROVED": "leave_approved.html",
    "LEAVE_REJECTED": "leave_rejected.html",
    "DOCUMENT_EXPIRY": "document_expiry.html",
    "PAYSLIP": "payslip.html",
}

# File Upload Configuration
FILE_UPLOAD_CONFIG = {
    "MAX_SIZE_MB": MAX_UPLOAD_SIZE_MB,
    "ALLOWED_EXTENSIONS": ALLOWED_FILE_TYPES,
    "UPLOAD_FOLDER": os.path.join(BASE_DIR, "uploads"),
}

# Create uploads directory if it doesn't exist
os.makedirs(FILE_UPLOAD_CONFIG["UPLOAD_FOLDER"], exist_ok=True)

# Logging Configuration
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    "handlers": {
        "console": {
            "level": "DEBUG" if DEBUG else "INFO",
            "class": "logging.StreamHandler",
            "formatter": "standard",
        },
        "file": {
            "level": "INFO",
            "class": "logging.handlers.RotatingFileHandler",
            "filename": LOG_FILE,
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "formatter": "standard",
        },
    },
    "loggers": {
        "": {
            "handlers": ["console", "file"],
            "level": "DEBUG" if DEBUG else "INFO",
            "propagate": True,
        },
    },
}
