from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import (
    ChecklistGenerateRequest, 
    ChecklistGenerateResponse, 
    EventChecklist,
    EventExtractResponse,
    ChecklistItemStatusUpdateRequest
)
from app.services.checklist_generator import ChecklistGenerator
from app.services.firebase_service import firebase_service
from app.middleware.auth import get_current_user, require_firebase
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/checklists/generate", response_model=ChecklistGenerateResponse)
async def generate_checklist(
    request: ChecklistGenerateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Generate an AI-powered checklist and timeline for an event.
    
    This endpoint takes an event and generates a comprehensive checklist
    with actionable tasks, timeline, and dependencies for event planning.
    
    Requires authentication.
    """
    try:
        # Initialize the checklist generator
        generator = ChecklistGenerator()
        
        # Generate the checklist
        result = await generator.generate_checklist(request)
        
        if not result.success:
            raise HTTPException(
                status_code=500,
                detail=result.message or "Failed to generate checklist"
            )
        
        # Save the checklist to Firebase if available
        if firebase_service.is_initialized and result.checklist:
            try:
                # Convert the checklist to a dict for Firestore storage
                checklist_data = result.checklist.dict()
                
                # Add user information
                checklist_data["user_email"] = current_user.get("email")
                checklist_data["user_name"] = current_user.get("name")
                
                # Save to Firestore
                doc_id = await firebase_service.save_checklist(checklist_data)
                if doc_id:
                    logger.info(f"Checklist saved to Firestore with ID: {doc_id}")
                else:
                    logger.warning("Failed to save checklist to Firestore")
            except Exception as e:
                logger.error(f"Error saving checklist to Firebase: {e}")
                # Don't fail the request if Firebase save fails
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate_checklist endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate checklist: {str(e)}"
        )

@router.get("/checklists", response_model=List[Dict[str, Any]])
async def get_user_checklists(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get all checklists for the authenticated user.
    
    Requires authentication.
    """
    require_firebase()
    
    try:
        checklists = await firebase_service.get_user_checklists(current_user["uid"])
        return checklists
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve user checklists: {str(e)}"
        )

@router.get("/checklists/{checklist_id}", response_model=EventChecklist)
async def get_checklist(
    checklist_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get a specific checklist by ID.
    
    Requires authentication and the checklist must belong to the authenticated user.
    """
    require_firebase()
    
    try:
        # Get user checklists and find the specific one
        checklists = await firebase_service.get_user_checklists(current_user["uid"])
        
        for checklist in checklists:
            if checklist.get("checklist_id") == checklist_id:
                return checklist
        
        raise HTTPException(
            status_code=404,
            detail="Checklist not found"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve checklist: {str(e)}"
        )

@router.get("/events/{event_id}/checklist", response_model=EventChecklist)
async def get_event_checklist(
    event_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get the checklist for a specific event.
    
    Requires authentication and the event must belong to the authenticated user.
    """
    require_firebase()
    
    try:
        logger.info(f"Request to get checklist for event {event_id} by user {current_user['uid']}")
        
        # Get user checklists and find the one for this event
        checklists = await firebase_service.get_user_checklists(current_user["uid"])
        logger.info(f"Found {len(checklists)} total checklists for user {current_user['uid']}")
        
        for checklist in checklists:
            if checklist.get("event_id") == event_id:
                logger.info(f"Found checklist {checklist.get('checklist_id')} for event {event_id} with {len(checklist.get('items') or [])} items")
                logger.info(f"Checklist progress: {checklist.get('completed_tasks', 0)}/{checklist.get('total_tasks', 0)} tasks completed")
                return checklist
        
        logger.warning(f"No checklist found for event {event_id}")
        raise HTTPException(
            status_code=404,
            detail="No checklist found for this event"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Exception retrieving checklist for event {event_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve event checklist: {str(e)}"
        )

@router.put("/checklists/{checklist_id}/items/{item_id}/status")
async def update_checklist_item_status(
    checklist_id: str,
    item_id: str,
    request: ChecklistItemStatusUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Update the status of a specific checklist item.
    
    Valid statuses: "pending", "in-progress", "completed"
    
    Requires authentication and the checklist must belong to the authenticated user.
    
    Request body:
    {
        "status": "pending" | "in-progress" | "completed"
    }
    """
    require_firebase()
    
    status = request.status
    logger.info(f"Request to update checklist {checklist_id}, item {item_id} to status: {status} by user {current_user['uid']}")
    
    if status not in ["pending", "in-progress", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status. Must be one of: pending, in-progress, completed"
        )
    
    try:
        # Verify the checklist belongs to the user
        checklists = await firebase_service.get_user_checklists(current_user["uid"])
        checklist_found = False
        
        for checklist in checklists:
            if checklist.get("checklist_id") == checklist_id:
                checklist_found = True
                logger.info(f"Checklist {checklist_id} found for user {current_user['uid']}")
                break
        
        if not checklist_found:
            logger.error(f"Checklist {checklist_id} not found for user {current_user['uid']}")
            raise HTTPException(
                status_code=404,
                detail="Checklist not found"
            )
        
        # Update the item status in Firebase
        logger.info(f"Updating item {item_id} status to {status} in Firebase")
        success = await firebase_service.update_checklist_item_status(
            checklist_id, item_id, status, current_user["uid"]
        )
        
        if not success:
            logger.error(f"Failed to update item {item_id} in checklist {checklist_id}")
            raise HTTPException(
                status_code=500,
                detail="Failed to update checklist item status"
            )
        
        logger.info(f"Successfully updated item {item_id} to status {status}")
        return {"message": "Checklist item status updated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Exception updating checklist item: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update checklist item status: {str(e)}"
        )

@router.delete("/checklists/{checklist_id}")
async def delete_checklist(
    checklist_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Delete a specific checklist by ID.
    
    Requires authentication and the checklist must belong to the authenticated user.
    """
    require_firebase()
    
    try:
        # Verify the checklist belongs to the user
        checklists = await firebase_service.get_user_checklists(current_user["uid"])
        checklist_found = False
        
        for checklist in checklists:
            if checklist.get("checklist_id") == checklist_id:
                checklist_found = True
                break
        
        if not checklist_found:
            raise HTTPException(
                status_code=404,
                detail="Checklist not found"
            )
        
        # Delete the checklist from Firestore
        firebase_service.db.collection("checklists").document(checklist_id).delete()
        
        return {"message": "Checklist deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete checklist: {str(e)}"
        )
