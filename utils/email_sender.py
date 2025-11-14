"""
Email sending utilities for HR Connect Pro+
"""
import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import Dict, List, Optional, Union

from jinja2 import Environment, FileSystemLoader

from config import (
    SMTP_SERVER,
    SMTP_PORT,
    SMTP_USERNAME,
    SMTP_PASSWORD,
    SMTP_USE_TLS,
    SMTP_USE_SSL,
    EMAIL_FROM,
    EMAIL_FROM_NAME,
    BASE_DIR,
)
from utils.logger import get_logger

logger = get_logger(__name__)

class EmailSender:
    """Handle sending emails with templates."""
    
    def __init__(self):
        self.smtp_server = SMTP_SERVER
        self.smtp_port = SMTP_PORT
        self.smtp_username = SMTP_USERNAME
        self.smtp_password = SMTP_PASSWORD
        self.use_tls = SMTP_USE_TLS
        self.use_ssl = SMTP_USE_SSL
        self.from_email = EMAIL_FROM
        self.from_name = EMAIL_FROM_NAME
        
        # Set up Jinja2 environment for email templates
        template_path = Path(BASE_DIR) / "templates" / "emails"
        self.env = Environment(
            loader=FileSystemLoader(template_path),
            autoescape=True
        )
    
    def _connect_to_smtp(self):
        """Establish connection to SMTP server."""
        try:
            if self.use_ssl:
                server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port)
            else:
                server = smtplib.SMTP(self.smtp_server, self.smtp_port)
                
            if self.use_tls and not self.use_ssl:
                server.starttls()
                
            if self.smtp_username and self.smtp_password:
                server.login(self.smtp_username, self.smtp_password)
                
            return server
            
        except Exception as e:
            logger.error(f"Failed to connect to SMTP server: {str(e)}")
            raise
    
    def _render_template(self, template_name: str, context: Dict) -> str:
        """Render an email template with the given context."""
        try:
            template = self.env.get_template(template_name)
            return template.render(**context)
        except Exception as e:
            logger.error(f"Error rendering email template {template_name}: {str(e)}")
            raise
    
    def send_email(
        self,
        to_emails: Union[str, List[str]],
        subject: str,
        template_name: str,
        context: Optional[Dict] = None,
        cc_emails: Optional[Union[str, List[str]]] = None,
        bcc_emails: Optional[Union[str, List[str]]] = None,
        reply_to: Optional[str] = None,
        attachments: Optional[List[Dict]] = None,
    ) -> bool:
        """
        Send an email using a template.
        
        Args:
            to_emails: Email address or list of email addresses to send to
            subject: Email subject
            template_name: Name of the template file (without extension)
            context: Dictionary of variables to pass to the template
            cc_emails: CC email address or list of addresses
            bcc_emails: BCC email address or list of addresses
            reply_to: Reply-to email address
            attachments: List of attachment dictionaries with 'filename' and 'content' keys
            
        Returns:
            bool: True if the email was sent successfully, False otherwise
        """
        if context is None:
            context = {}
            
        # Convert single email to list if needed
        if isinstance(to_emails, str):
            to_emails = [to_emails]
            
        # Add default context variables
        context.setdefault('app_name', 'HR Connect Pro+')
        context.setdefault('current_year', str(datetime.now().year))
        
        try:
            # Render email body from template
            html_content = self._render_template(f"{template_name}.html", context)
            
            # Create message container
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f'"{self.from_name}" <{self.from_email}>'
            msg['To'] = ', '.join(to_emails)
            
            if cc_emails:
                if isinstance(cc_emails, str):
                    cc_emails = [cc_emails]
                msg['Cc'] = ', '.join(cc_emails)
                
            if bcc_emails:
                if isinstance(bcc_emails, str):
                    bcc_emails = [bcc_emails]
                msg['Bcc'] = ', '.join(bcc_emails)
                
            if reply_to:
                msg.add_header('Reply-To', reply_to)
            
            # Attach HTML content
            msg.attach(MIMEText(html_content, 'html'))
            
            # Handle attachments if any
            if attachments:
                for attachment in attachments:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment['content'])
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename="{attachment["filename"]}"'
                    )
                    msg.attach(part)
            
            # Connect to SMTP server and send email
            with self._connect_to_smtp() as server:
                server.send_message(msg)
            
            logger.info(f"Email sent to {', '.join(to_emails)} with subject: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}", exc_info=True)
            return False
    
    # Common email templates
    
    def send_welcome_email(self, to_email: str, username: str, login_url: str) -> bool:
        """Send a welcome email to a new user."""
        return self.send_email(
            to_emails=to_email,
            subject="Welcome to HR Connect Pro+",
            template_name="welcome",
            context={
                'username': username,
                'login_url': login_url,
                'support_email': 'support@hrconnect.com',
            }
        )
    
    def send_password_reset_email(self, to_email: str, reset_url: str) -> bool:
        """Send a password reset email."""
        return self.send_email(
            to_emails=to_email,
            subject="Password Reset Request",
            template_name="password_reset",
            context={
                'reset_url': reset_url,
                'expiry_hours': 24,  # Default expiry time in hours
            }
        )
    
    def send_leave_status_update(
        self, 
        to_email: str, 
        username: str, 
        leave_id: str, 
        status: str,
        start_date: str,
        end_date: str,
        reason: str,
        manager_comments: Optional[str] = None
    ) -> bool:
        """Send an email notification about leave status update."""
        return self.send_email(
            to_emails=to_email,
            subject=f"Leave Request {status.capitalize()}",
            template_name="leave_status_update",
            context={
                'username': username,
                'status': status,
                'leave_id': leave_id,
                'start_date': start_date,
                'end_date': end_date,
                'reason': reason,
                'manager_comments': manager_comments or "No comments provided.",
                'dashboard_url': f"{os.getenv('APP_URL')}/dashboard",
            }
        )
    
    def send_document_expiry_notice(
        self,
        to_email: str,
        username: str,
        document_name: str,
        expiry_date: str,
        days_until_expiry: int
    ) -> bool:
        """Send a document expiry notice email."""
        return self.send_email(
            to_emails=to_email,
            subject=f"Document Expiry Notice: {document_name}",
            template_name="document_expiry",
            context={
                'username': username,
                'document_name': document_name,
                'expiry_date': expiry_date,
                'days_until_expiry': days_until_expiry,
                'documents_url': f"{os.getenv('APP_URL')}/documents",
            }
        )
