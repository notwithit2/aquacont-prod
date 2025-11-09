"""Email service for verification and notifications"""
import logging
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from typing import Optional

from ..core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Handles email verification and notifications"""
    
    def __init__(self):
        self.verification_codes = {}  # In-memory storage for demo
        self.code_expiry_minutes = 15
        self.smtp_enabled = settings.SMTP_ENABLED
        
        if self.smtp_enabled:
            logger.info("EmailService initialized (SMTP enabled)")
        else:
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
        """Send verification email"""
        if not self.smtp_enabled:
            # Mock mode - just log
            logger.info(f"[MOCK] Sending verification email to {email}")
            logger.info(f"[MOCK] Verification code: {code}")
            logger.info(f"[MOCK] Code expires in {self.code_expiry_minutes} minutes")
            return True
        
        try:
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = 'AquaCont Email Verification'
            msg['From'] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM}>"
            msg['To'] = email
            
            # Create HTML and plain text versions
            text = f"""
            AquaCont Email Verification
            
            Your verification code is: {code}
            
            This code will expire in {self.code_expiry_minutes} minutes.
            
            If you didn't request this code, please ignore this email.
            """
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                  <h2 style="color: #0082E0;">AquaCont Email Verification</h2>
                  <p>Your verification code is:</p>
                  <div style="background: #f4f4f4; padding: 15px; text-align: center; font-size: 24px; font-weight: bold; letter-spacing: 5px; margin: 20px 0;">
                    {code}
                  </div>
                  <p>This code will expire in <strong>{self.code_expiry_minutes} minutes</strong>.</p>
                  <p style="color: #666; font-size: 12px; margin-top: 30px;">
                    If you didn't request this code, please ignore this email.
                  </p>
                </div>
              </body>
            </html>
            """
            
            # Attach both versions
            part1 = MIMEText(text, 'plain')
            part2 = MIMEText(html, 'html')
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"Verification email sent to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send verification email to {email}: {e}")
            return False
    
    def send_password_reset_email(self, email: str, reset_token: str) -> bool:
        """Send password reset email"""
        if not self.smtp_enabled:
            logger.info(f"[MOCK] Sending password reset email to {email}")
            logger.info(f"[MOCK] Reset token: {reset_token}")
            return True
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = 'AquaCont Password Reset'
            msg['From'] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM}>"
            msg['To'] = email
            
            # Create reset link (adjust URL for your deployment)
            reset_link = f"http://localhost:5000/reset-password?token={reset_token}"
            
            text = f"""
            AquaCont Password Reset
            
            Click the link below to reset your password:
            {reset_link}
            
            This link will expire in 1 hour.
            
            If you didn't request a password reset, please ignore this email.
            """
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                  <h2 style="color: #0082E0;">AquaCont Password Reset</h2>
                  <p>Click the button below to reset your password:</p>
                  <div style="text-align: center; margin: 30px 0;">
                    <a href="{reset_link}" style="background: #0082E0; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                      Reset Password
                    </a>
                  </div>
                  <p>Or copy and paste this link into your browser:</p>
                  <p style="background: #f4f4f4; padding: 10px; word-break: break-all;">{reset_link}</p>
                  <p style="color: #666; font-size: 12px; margin-top: 30px;">
                    This link will expire in 1 hour. If you didn't request a password reset, please ignore this email.
                  </p>
                </div>
              </body>
            </html>
            """
            
            part1 = MIMEText(text, 'plain')
            part2 = MIMEText(html, 'html')
            msg.attach(part1)
            msg.attach(part2)
            
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"Password reset email sent to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send password reset email to {email}: {e}")
            return False


# Global email service instance
email_service = EmailService()
