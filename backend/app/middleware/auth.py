"""
Authentication middleware for Firebase token verification.
"""
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, Dict, Any
from app.services.firebase_service import firebase_service
import logging

logger = logging.getLogger(__name__)

# HTTP Bearer token scheme
security = HTTPBearer()
security_optional = HTTPBearer(auto_error=False)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """
    Dependency to get current authenticated user from Firebase token.
    
    Args:
        credentials: HTTP Bearer credentials
        
    Returns:
        User information from Firebase token
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    if not firebase_service.is_initialized:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase authentication service is not available"
        )
    
    token = credentials.credentials
    
    # Verify the Firebase token
    user_info = await firebase_service.verify_token(token)
    
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
    
    return user_info

async def get_current_user_optional(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_optional)) -> Optional[Dict[str, Any]]:
    """
    Optional dependency to get current authenticated user from Firebase token.
    Returns None if no token provided or token is invalid.
    
    Args:
        credentials: Optional HTTP Bearer credentials
        
    Returns:
        User information from Firebase token or None
    """
    if not credentials:
        return None
    
    if not firebase_service.is_initialized:
        logger.warning("Firebase authentication service is not available")
        return None
    
    token = credentials.credentials
    
    try:
        user_info = await firebase_service.verify_token(token)
        return user_info
    except Exception as e:
        logger.warning(f"Token verification failed: {e}")
        return None

def require_firebase() -> bool:
    """
    Check if Firebase is properly initialized.
    
    Returns:
        True if Firebase is initialized
        
    Raises:
        HTTPException: If Firebase is not initialized
    """
    if not firebase_service.is_initialized:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase service is not available. Please check Firebase configuration."
        )
    return True
