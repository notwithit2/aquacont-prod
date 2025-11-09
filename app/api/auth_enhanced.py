"""Enhanced authentication routes with email verification and 2FA"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
import json

from ..core.config import settings
from ..core.database import get_db
from ..core.models import User
from ..api.auth import get_password_hash, get_current_active_user
from ..services.email_service import email_service
from ..services.twofa_service import twofa_service

router = APIRouter()


# Request/Response models
class EmailVerificationRequest(BaseModel):
    email: EmailStr


class VerifyCodeRequest(BaseModel):
    email: EmailStr
    code: str


class Enable2FAResponse(BaseModel):
    secret: str
    qr_code: str
    backup_codes: list[str]


class Verify2FARequest(BaseModel):
    token: str


# Email Verification Endpoints
@router.post("/send-verification")
async def send_verification_code(
    request: EmailVerificationRequest,
    db: Session = Depends(get_db)
):
    """Send email verification code"""
    # Check if email exists
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email not found"
        )
    
    if user.email_verified:
        return {"message": "Email already verified"}
    
    # Generate and send code
    code = email_service.generate_verification_code(request.email)
    email_service.send_verification_email(request.email, code)
    
    return {
        "message": "Verification code sent",
        "email": request.email,
        "expires_in_minutes": 15
    }


@router.post("/verify-email")
async def verify_email(
    request: VerifyCodeRequest,
    db: Session = Depends(get_db)
):
    """Verify email with code"""
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email not found"
        )
    
    # Verify code
    if not email_service.verify_code(request.email, request.code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification code"
        )
    
    # Mark email as verified
    user.email_verified = True
    user.email_verified_at = datetime.utcnow()
    db.commit()
    
    return {
        "message": "Email verified successfully",
        "email": request.email
    }


# 2FA Endpoints
@router.post("/2fa/enable", response_model=Enable2FAResponse)
async def enable_2fa(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Enable 2FA for user"""
    if current_user.twofa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA is already enabled"
        )
    
    # Generate secret and QR code
    secret = twofa_service.generate_secret()
    qr_code = twofa_service.generate_qr_code(current_user.username, secret)
    backup_codes = twofa_service.generate_backup_codes()
    
    # Store secret (not enabled yet until verified)
    current_user.twofa_secret = secret
    current_user.backup_codes = json.dumps(backup_codes)
    db.commit()
    
    return {
        "secret": secret,
        "qr_code": qr_code,
        "backup_codes": backup_codes
    }


@router.post("/2fa/verify-and-enable")
async def verify_and_enable_2fa(
    request: Verify2FARequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Verify 2FA token and enable 2FA"""
    if not current_user.twofa_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA setup not initiated"
        )
    
    # Verify token
    if not twofa_service.verify_token(current_user.twofa_secret, request.token):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid 2FA token"
        )
    
    # Enable 2FA
    current_user.twofa_enabled = True
    db.commit()
    
    return {
        "message": "2FA enabled successfully",
        "enabled": True
    }


@router.post("/2fa/disable")
async def disable_2fa(
    request: Verify2FARequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Disable 2FA (requires token verification)"""
    if not current_user.twofa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2FA is not enabled"
        )
    
    # Verify token before disabling
    if not twofa_service.verify_token(current_user.twofa_secret, request.token):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid 2FA token"
        )
    
    # Disable 2FA
    current_user.twofa_enabled = False
    current_user.twofa_secret = None
    current_user.backup_codes = None
    db.commit()
    
    return {
        "message": "2FA disabled successfully",
        "enabled": False
    }


@router.get("/2fa/status")
async def get_2fa_status(
    current_user: User = Depends(get_current_active_user)
):
    """Get 2FA status for current user"""
    return {
        "enabled": current_user.twofa_enabled,
        "email_verified": current_user.email_verified
    }
