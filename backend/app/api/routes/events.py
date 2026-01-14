from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import EventExtractRequest, EventExtractResponse, ChecklistGenerateRequest, EventUpdateRequest, ChecklistUpdateRequest
from app.services.event_extractor import EventExtractor
from app.services.checklist_generator import ChecklistGenerator
from app.services.firebase_service import firebase_service
from app.middleware.auth import get_current_user, get_current_user_optional, require_firebase
from firebase_admin import firestore
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/events/extract", response_model=EventExtractResponse)
async def extract_event(
    request: EventExtractRequest,
    current_user: Optional[Dict[str, Any]] = Depends(get_current_user_optional)
):
    """
    Extract event information from natural language text.
    
    This endpoint uses AI-powered natural language processing to extract
    structured event data from unstructured text input.
    
    Authentication is optional - events are always saved to Firebase when available.
    Authenticated users will have their events linked to their user account.
    """
    # Use authenticated user ID if available, otherwise use anonymous identifier
    user_id = current_user["uid"] if current_user else "anonymous_user"
    
    # Initialize the event extractor
    extractor = EventExtractor()
    
    # Extract event information using AI
    try:
        extracted_event = await extractor.extract_event(request, user_id)
        
        # Save the event to Firebase if available (regardless of authentication)
        if firebase_service.is_initialized:
            try:
                # Convert the response to a dict for Firestore storage
                event_data = extracted_event.dict()
                event_data["created_at"] = datetime.now(timezone.utc).isoformat()
                
                # Add authentication status to the event data
                event_data["authenticated"] = current_user is not None
                if current_user:
                    event_data["user_email"] = current_user.get("email")
                    event_data["user_name"] = current_user.get("name")
                
                # Save to Firestore
                doc_id = await firebase_service.save_event(event_data)
                if doc_id:
                    # Update event_id in both the response and Firestore document
                    extracted_event.event_id = doc_id
                    await firebase_service.update_event(doc_id, user_id, {"event_id": doc_id})
                    auth_status = "authenticated" if current_user else "anonymous"
                    logger.info(f"Event saved to Firestore with ID: {doc_id} ({auth_status})")
                else:
                    logger.warning("Failed to save event to Firestore")
            except Exception as e:
                logger.error(f"Error saving event to Firebase: {e}")
                # Don't fail the request if Firebase save fails
        else:
            logger.warning("Firebase not initialized - event not saved to database")
        
        return extracted_event
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to extract event information: {str(e)}"
        )

@router.get("/events")
async def get_all_user_events(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get all events for the authenticated user.
    
    Requires authentication.
    Returns events with count for convenience.
    """
    require_firebase()
    
    try:
        events = await firebase_service.get_user_events(current_user["uid"])
        return {
            "events": events,
            "count": len(events)
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve user events: {str(e)}"
        )

@router.get("/events/{event_id}")
async def get_event(
    event_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get a specific event by ID with full vendor details.
    
    Requires authentication and the event must belong to the authenticated user.
    Returns event with populated vendor objects including metadata.
    """
    require_firebase()
    
    try:
        # Get user events and find the specific one
        events = await firebase_service.get_user_events(current_user["uid"])
        
        event_data = None
        for event in events:
            if event.get("id") == event_id:
                event_data = event
                break
        
        if not event_data:
            raise HTTPException(
                status_code=404,
                detail="Event not found"
            )
        
        # Get full vendor details for each saved vendor
        vendors_with_details = []
        if event_data.get("vendors"):
            for vendor_obj in (event_data.get("vendors") or []):
                vendor_id = vendor_obj.get("vendor_id")
                try:
                    # Fetch vendor details from vendors collection
                    vendor_doc = firebase_service.db.collection("vendors").document(vendor_id).get()
                    if vendor_doc.exists:
                        vendor_data = vendor_doc.to_dict()
                        vendors_with_details.append({
                            **vendor_obj,  # metadata (added_at, added_via, etc.)
                            "vendor_name": vendor_data.get("name"),
                            "category": vendor_data.get("category"),
                            "rating": vendor_data.get("rating"),
                            "location": vendor_data.get("location"),
                            "specialty": vendor_data.get("specialty")
                        })
                    else:
                        # Vendor doesn't exist anymore, include with warning
                        logger.warning(f"Vendor {vendor_id} not found in vendors collection")
                        vendors_with_details.append({
                            **vendor_obj,
                            "vendor_name": f"Vendor {vendor_id} (unavailable)",
                            "category": "unknown",
                            "rating": 0,
                            "location": None
                        })
                except Exception as e:
                    logger.error(f"Error fetching vendor {vendor_id}: {e}")
                    # Include vendor with error indicator
                    vendors_with_details.append({
                        **vendor_obj,
                        "vendor_name": f"Vendor {vendor_id} (error loading)",
                        "category": "unknown",
                        "rating": 0,
                        "location": None
                    })
        
        # Add populated vendors to event response
        event_data["vendors"] = vendors_with_details
        
        return event_data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve event: {str(e)}"
        )

@router.delete("/events/{event_id}")
async def delete_event(
    event_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Delete a specific event by ID.
    
    Requires authentication and the event must belong to the authenticated user.
    """
    require_firebase()
    
    try:
        # Get user events to verify ownership
        events = await firebase_service.get_user_events(current_user["uid"])
        
        event_found = False
        for event in events:
            if event.get("id") == event_id:
                event_found = True
                break
        
        if not event_found:
            raise HTTPException(
                status_code=404,
                detail="Event not found"
            )
        
        # Delete the event from Firestore
        firebase_service.db.collection("events").document(event_id).delete()
        
        return {"message": "Event deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete event: {str(e)}"
        )

@router.put("/events/{event_id}")
async def update_event(
    event_id: str,
    update_request: EventUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Update an existing event.
    
    Requires authentication and the event must belong to the authenticated user.
    Only the fields provided in the request will be updated.
    """
    require_firebase()
    
    try:
        # Convert the Pydantic model to dict, excluding None values
        update_data = update_request.dict(exclude_none=True)
        
        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No fields to update"
            )
        
        # Update the event in Firestore
        success = await firebase_service.update_event(event_id, current_user["uid"], update_data)
        
        if not success:
            raise HTTPException(
                status_code=404,
                detail="Event not found or you don't have permission to update it"
            )
        
        return {
            "message": "Event updated successfully",
            "event_id": event_id,
            "updated_fields": list(update_data.keys())
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update event: {str(e)}"
        )


@router.post("/events/{event_id}/collaborators")
async def add_collaborator(
    event_id: str,
    payload: Dict[str, str],
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Add a collaborator user_id to an event. Only the event owner may add collaborators.

    Payload: { "user_id": "<uid>" }
    """
    require_firebase()

    user_id_to_add = payload.get("user_id")
    if not user_id_to_add:
        raise HTTPException(status_code=400, detail="Missing user_id in request body")

    try:
        event_ref = firebase_service.db.collection("events").document(event_id)
        event_doc = event_ref.get()
        if not event_doc.exists:
            raise HTTPException(status_code=404, detail="Event not found")

        event_data = event_doc.to_dict()
        # Only the owner may add collaborators
        if event_data.get("user_id") != current_user.get("uid"):
            raise HTTPException(status_code=403, detail="You do not have permission to modify collaborators on this event")

        # Append collaborator using ArrayUnion
        event_ref.update({
            "collaborators": firestore.ArrayUnion([user_id_to_add]),
            "updated_at": firestore.SERVER_TIMESTAMP
        })

        return {"message": "Collaborator added", "event_id": event_id, "user_id": user_id_to_add}

    except HTTPException:
        raise
    except Exception as e:
        import logging
        logging.error(f"Failed to add collaborator to event {event_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to add collaborator to event")


@router.delete("/events/{event_id}/vendors/{vendor_id}")
async def remove_vendor_from_event(
    event_id: str,
    vendor_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Remove a vendor ID from an event's vendor list. Requires authentication and ownership of the event.

    This uses Firestore ArrayRemove to atomically remove the vendor_id from the vendor_ids array.
    """
    require_firebase()

    try:
        # Verify event exists
        event_ref = firebase_service.db.collection("events").document(event_id)
        event_doc = event_ref.get()
        if not event_doc.exists:
            raise HTTPException(status_code=404, detail="Event not found")

        event_data = event_doc.to_dict()
        # Only the owner may remove vendors
        if event_data.get("user_id") != current_user.get("uid"):
            raise HTTPException(status_code=403, detail="You do not have permission to modify this event")

        # Remove the vendor_id using ArrayRemove
        event_ref.update({
            "vendor_ids": firestore.ArrayRemove([vendor_id]),
            "updated_at": firestore.SERVER_TIMESTAMP
        })

        return {"message": "Vendor removed from event", "event_id": event_id, "vendor_id": vendor_id}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to remove vendor {vendor_id} from event {event_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to remove vendor from event")

@router.post("/events/extract-with-checklist")
async def extract_event_with_checklist(
    request: EventExtractRequest,
    current_user: Optional[Dict[str, Any]] = Depends(get_current_user_optional)
):
    """
    Extract event information from natural language text AND generate a checklist.
    
    This endpoint combines event extraction with AI-generated checklist creation,
    providing a complete event planning solution in one call.
    
    Authentication is optional - events and checklists are always saved to Firebase when available.
    Authenticated users will have their events and checklists linked to their user account.
    """
    # Use authenticated user ID if available, otherwise use anonymous identifier
    user_id = current_user["uid"] if current_user else "anonymous_user"
    
    # Initialize the event extractor
    extractor = EventExtractor()
    
    try:
        # Extract event information using AI
        extracted_event = await extractor.extract_event(request, user_id)
        
        # Save the event to Firebase if available
        event_doc_id = None
        if firebase_service.is_initialized:
            try:
                # Convert the response to a dict for Firestore storage
                event_data = extracted_event.dict()
                event_data["created_at"] = datetime.now(timezone.utc).isoformat()
                
                # Add authentication status to the event data
                event_data["authenticated"] = current_user is not None
                if current_user:
                    event_data["user_email"] = current_user.get("email")
                    event_data["user_name"] = current_user.get("name")
                
                # Save to Firestore
                event_doc_id = await firebase_service.save_event(event_data)
                if event_doc_id:
                    # Update the extracted_event with the Firestore document ID
                    extracted_event.event_id = event_doc_id
                    # Update the event_id field in Firestore to match the document ID
                    await firebase_service.update_event(event_doc_id, user_id, {"event_id": event_doc_id})
                    auth_status = "authenticated" if current_user else "anonymous"
                    logger.info(f"Event saved to Firestore with ID: {event_doc_id} ({auth_status})")
                else:
                    logger.warning("Failed to save event to Firestore")
            except Exception as e:
                logger.error(f"Error saving event to Firebase: {e}")
                # Don't fail the request if Firebase save fails
        
        # Generate checklist for the event
        checklist = None
        checklist_generation_attempted = False
        checklist_generation_error = None
        
        # For development/testing: generate checklist even without authentication
        # In production, this should be: if current_user:
        if True:  # Generate checklist for all users in development - FORCED RELOAD
            try:
                logger.info(f"Starting checklist generation for event: {extracted_event.event_id}")
                generator = ChecklistGenerator()
                checklist_request = ChecklistGenerateRequest(
                    event_id=extracted_event.event_id,
                    user_id=user_id,
                    event_data=extracted_event
                )
                
                logger.info(f"Calling checklist generator...")
                checklist_result = await generator.generate_checklist(checklist_request)
                checklist_generation_attempted = True
                logger.info(f"Checklist generation result: success={checklist_result.success}, message={checklist_result.message}")
                
                if checklist_result.success and checklist_result.checklist:
                    checklist = checklist_result.checklist
                    logger.info(f"Checklist generated successfully with {len(checklist.items)} items")
                    
                    # Save checklist to Firebase if available
                    if firebase_service.is_initialized:
                        try:
                            checklist_data = checklist.dict()
                            checklist_data["user_email"] = current_user.get("email") if current_user else "anonymous"
                            checklist_data["user_name"] = current_user.get("name") if current_user else "Anonymous User"
                            
                            checklist_doc_id = await firebase_service.save_checklist(checklist_data)
                            if checklist_doc_id:
                                # Update the checklist with the Firestore document ID
                                checklist.checklist_id = checklist_doc_id
                                # Update the checklist_id field in Firestore to match the document ID
                                await firebase_service.update_checklist(checklist_doc_id, user_id, {"checklist_id": checklist_doc_id})
                                logger.info(f"Checklist saved to Firestore with ID: {checklist_doc_id}")
                            else:
                                logger.warning("Failed to save checklist to Firestore")
                        except Exception as e:
                            logger.error(f"Error saving checklist to Firebase: {e}")
                else:
                    checklist_generation_error = checklist_result.message
                    logger.warning(f"Failed to generate checklist: {checklist_result.message}")
            except Exception as e:
                checklist_generation_attempted = True
                checklist_generation_error = str(e)
                logger.error(f"Error generating checklist: {e}")
                import traceback
                logger.error(f"Checklist generation traceback: {traceback.format_exc()}")
                # Don't fail the request if checklist generation fails
        
        # Return the combined response
        response = {
            "event": extracted_event,
            "checklist": checklist,
            "event_saved": event_doc_id is not None,
            "checklist_generated": checklist is not None,
            "checklist_generation_attempted": checklist_generation_attempted,
            "checklist_generation_error": checklist_generation_error,
            "requires_auth_for_checklist": False  # For development: always allow checklist generation
        }
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to extract event and generate checklist: {str(e)}"
        )

@router.put("/checklists/{checklist_id}")
async def update_checklist(
    checklist_id: str,
    update_request: ChecklistUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Update an existing checklist.
    
    Requires authentication and the checklist must belong to the authenticated user.
    You can update the items array and/or timeline array.
    """
    require_firebase()
    
    try:
        # Convert the Pydantic model to dict, excluding None values
        update_data = update_request.dict(exclude_none=True)
        
        if not update_data:
            raise HTTPException(
                status_code=400,
                detail="No fields to update"
            )
        
        # Recalculate progress if items were updated
        if "items" in update_data:
            items = update_data["items"]
            total_tasks = len(items)
            completed_tasks = len([item for item in items if item.get("status") == "completed"])
            update_data["total_tasks"] = total_tasks
            update_data["completed_tasks"] = completed_tasks
            update_data["progress_percentage"] = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        # Update the checklist in Firestore
        success = await firebase_service.update_checklist(checklist_id, current_user["uid"], update_data)
        
        if not success:
            raise HTTPException(
                status_code=404,
                detail="Checklist not found or you don't have permission to update it"
            )
        
        return {
            "message": "Checklist updated successfully",
            "checklist_id": checklist_id,
            "updated_fields": list(update_data.keys())
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update checklist: {str(e)}"
        )
