"""API dependencies for authentication and authorization"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.models import User
from .auth import get_current_active_user


async def get_optional_user(
    token: Optional[str] = None,
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Get current user if authenticated, None otherwise"""
    if not token:
        return None
    
    try:
        return await get_current_active_user(token, db)
    except:
        return None


async def require_admin(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require admin privileges"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user
