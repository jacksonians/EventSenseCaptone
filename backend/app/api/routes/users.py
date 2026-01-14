"""
User management routes for Firebase authentication.
"""
from fastapi import APIRouter, HTTPException, Depends
from app.services.firebase_service import firebase_service
from app.middleware.auth import get_current_user, require_firebase
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/user/profile")
async def get_user_profile(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get the current user's profile information.
    
    Requires authentication.
    """
    require_firebase()
    
    try:
        # Get user document from Firestore
        user_doc = await firebase_service.get_user_document(current_user["uid"])
        
        if user_doc:
            return {
                "uid": current_user["uid"],
                "email": current_user.get("email"),
                "name": current_user.get("name"),
                "picture": current_user.get("picture"),
                "email_verified": current_user.get("email_verified", False),
                "profile": user_doc
            }
        else:
            # Return basic Firebase Auth info if no Firestore document
            return {
                "uid": current_user["uid"],
                "email": current_user.get("email"),
                "name": current_user.get("name"),
                "picture": current_user.get("picture"),
                "email_verified": current_user.get("email_verified", False),
                "profile": None
            }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve user profile: {str(e)}"
        )

@router.put("/user/profile")
async def update_user_profile(
    profile_data: Dict[str, Any],
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Update the current user's profile information.
    
    Requires authentication.
    """
    require_firebase()
    
    try:
        # Update user document in Firestore
        success = await firebase_service.update_user_document(current_user["uid"], profile_data)
        
        if success:
            return {"message": "Profile updated successfully"}
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to update profile"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update user profile: {str(e)}"
        )

@router.post("/user/initialize")
async def initialize_user_profile(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Initialize user profile in Firestore.
    
    This endpoint creates a user document in Firestore with basic information
    from Firebase Auth. It's safe to call multiple times.
    
    Requires authentication.
    """
    require_firebase()
    
    try:
        # Check if user document already exists
        existing_doc = await firebase_service.get_user_document(current_user["uid"])
        
        if existing_doc:
            return {"message": "User profile already exists", "profile": existing_doc}
        
        # Create initial user document
        user_data = {
            "uid": current_user["uid"],
            "email": current_user.get("email"),
            "name": current_user.get("name"),
            "picture": current_user.get("picture"),
            "email_verified": current_user.get("email_verified", False),
            "created_at": current_user.get("firebase", {}).get("sign_in_provider"),
            "preferences": {
                "notifications": True,
                "theme": "light"
            }
        }
        
        success = await firebase_service.create_user_document(current_user["uid"], user_data)
        
        if success:
            return {"message": "User profile initialized successfully", "profile": user_data}
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to initialize user profile"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to initialize user profile: {str(e)}"
        )

@router.get("/user/stats")
async def get_user_stats(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get user statistics (event count, etc.).
    
    Requires authentication.
    """
    require_firebase()
    
    try:
        # Get user events count
        events = await firebase_service.get_user_events(current_user["uid"])
        
        stats = {
            "total_events": len(events),
            "recent_events": len([e for e in events if e.get("created_at")])  # Events with creation time
        }
        
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve user stats: {str(e)}"
        )
