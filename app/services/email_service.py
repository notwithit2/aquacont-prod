"""Email service for verification and notifications"""
import logging
import secrets
from datetime import datetime, timedelta
from typing import Optional

logger = logging.getLogger(__name__)


class EmailService:
    """Handles email verification and notifications"""
    
    def __init__(self):
        self.verification_codes = {}  # In-memory storage for demo
        self.code_expiry_minutes = 15
        logger.info("EmailService initialized (mock mode)")
    
    def generate_verification_code(self, email: str) -> str:
        """Generate a 6-digit verification code"""
        code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
        
        # Store code with expiry
        self.verification_codes[email] = {
            'code': code,
            'expires_at': datetime.utcnow() + timedelta(minutes=self.code_expiry_minutes),
            'attempts': 0
        }
        
        logger.info(f"Generated verification code for {email}: {code}")
        return code
    
    def verify_code(self, email: str, code: str) -> bool:
        """Verify a verification code"""
        if email not in self.verification_codes:
            logger.warning(f"No verification code found for {email}")
            return False
        
        stored = self.verification_codes[email]
        
        # Check if expired
        if datetime.utcnow() > stored['expires_at']:
            logger.warning(f"Verification code expired for {email}")
            del self.verification_codes[email]
            return False
        
        # Check attempts (max 3)
        if stored['attempts'] >= 3:
            logger.warning(f"Too many attempts for {email}")
            del self.verification_codes[email]
            return False
        
        # Verify code
        if stored['code'] == code:
            logger.info(f"Verification successful for {email}")
            del self.verification_codes[email]
            return True
        else:
            stored['attempts'] += 1
            logger.warning(f"Invalid code for {email} (attempt {stored['attempts']})")
            return False
    
    def send_verification_email(self, email: str, code: str) -> bool:
        """Send verification email (mock implementation)"""
        # In production, this would use SMTP or email service API
        logger.info(f"[MOCK] Sending verification email to {email}")
        logger.info(f"[MOCK] Verification code: {code}")
        logger.info(f"[MOCK] Code expires in {self.code_expiry_minutes} minutes")
        
        # TODO: Implement actual email sending
        # Example with SMTP:
        # import smtplib
        # from email.mime.text import MIMEText
        # msg = MIMEText(f"Your verification code is: {code}")
        # msg['Subject'] = 'AquaCont Email Verification'
        # msg['From'] = settings.SMTP_FROM
        # msg['To'] = email
        # with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        #     server.starttls()
        #     server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        #     server.send_message(msg)
        
        return True
    
    def send_password_reset_email(self, email: str, reset_token: str) -> bool:
        """Send password reset email (mock implementation)"""
        logger.info(f"[MOCK] Sending password reset email to {email}")
        logger.info(f"[MOCK] Reset token: {reset_token}")
        
        # TODO: Implement actual email sending
        return True


# Global email service instance
email_service = EmailService()
