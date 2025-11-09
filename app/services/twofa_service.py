"""Two-Factor Authentication service"""
import logging
import pyotp
import qrcode
import io
import base64
from typing import Optional

logger = logging.getLogger(__name__)


class TwoFactorAuthService:
    """Handles 2FA setup and verification"""
    
    def __init__(self):
        self.issuer_name = "AquaCont"
        logger.info("TwoFactorAuthService initialized")
    
    def generate_secret(self) -> str:
        """Generate a new TOTP secret"""
        secret = pyotp.random_base32()
        logger.info("Generated new 2FA secret")
        return secret
    
    def get_provisioning_uri(self, username: str, secret: str) -> str:
        """Get provisioning URI for QR code"""
        totp = pyotp.TOTP(secret)
        uri = totp.provisioning_uri(
            name=username,
            issuer_name=self.issuer_name
        )
        return uri
    
    def generate_qr_code(self, username: str, secret: str) -> str:
        """Generate QR code as base64 image"""
        uri = self.get_provisioning_uri(username, secret)
        
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(uri)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        logger.info(f"Generated QR code for {username}")
        return f"data:image/png;base64,{img_str}"
    
    def verify_token(self, secret: str, token: str) -> bool:
        """Verify a TOTP token"""
        totp = pyotp.TOTP(secret)
        
        # Verify with a window of ±1 time step (30 seconds)
        is_valid = totp.verify(token, valid_window=1)
        
        if is_valid:
            logger.info("2FA token verified successfully")
        else:
            logger.warning("Invalid 2FA token")
        
        return is_valid
    
    def generate_backup_codes(self, count: int = 10) -> list[str]:
        """Generate backup codes for account recovery"""
        import secrets
        codes = []
        
        for _ in range(count):
            # Generate 8-character alphanumeric code
            code = ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(8))
            # Format as XXXX-XXXX
            formatted = f"{code[:4]}-{code[4:]}"
            codes.append(formatted)
        
        logger.info(f"Generated {count} backup codes")
        return codes


# Global 2FA service instance
twofa_service = TwoFactorAuthService()
