from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from app.services.firebase_service import firebase_service
from app.middleware.auth import get_current_user, require_firebase
from firebase_admin import firestore
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/vendors")
async def list_vendors():
    """Return all vendor documents from Firestore."""
    require_firebase()
    try:
        vendors_ref = firebase_service.db.collection("vendors")
        docs = vendors_ref.stream()

        result = []
        for doc in docs:
            data = doc.to_dict()
            data["vendor_id"] = doc.id
            result.append(data)

        return {"vendors": result}
    except Exception as e:
        logger.error(f"Failed to list vendors: {e}")
        raise HTTPException(status_code=500, detail="Failed to list vendors")


@router.post("/events/{event_id}/vendors")
async def add_vendor_to_event(event_id: str, payload: Dict[str, Any], current_user: Dict[str, Any] = Depends(get_current_user)):
    """Save a vendor to an event with metadata.
    
    This endpoint:
    1. Validates vendor exists
    2. Validates event exists and ownership
    3. Creates EventVendor object with metadata
    4. Updates event.vendors[] array
    5. Updates event.vendor_ids[] for backwards compatibility
    6. Updates vendor_selection_method if needed
    7. Returns saved vendor data
    
    Payload: {
        "vendor_id": "<vendorId>",
        "added_via": "ai_suggestion" | "manual" | "collaborator",  // Optional, defaults to "manual"
        "suggestion_score": 95.0,  // Optional, only for AI suggestions
        "suggestion_id": "suggestion_789",  // Optional, only for AI suggestions
        "estimated_cost_range": "low" | "medium" | "high"  // Optional
    }
    """
    require_firebase()

    # Extract payload
    vendor_id = payload.get("vendor_id")
    added_via = payload.get("added_via", "manual")
    suggestion_score = payload.get("suggestion_score")
    suggestion_id = payload.get("suggestion_id")
    estimated_cost_range = payload.get("estimated_cost_range")
    
    # Validation
    if not vendor_id:
        raise HTTPException(status_code=400, detail="Missing vendor_id in request body")

    try:
        # 1. Verify vendor exists
        vendor_doc = firebase_service.db.collection("vendors").document(vendor_id).get()
        if not vendor_doc.exists:
            raise HTTPException(status_code=404, detail="Vendor not found")
        
        vendor_data = vendor_doc.to_dict()

        # 2. Verify event exists and ownership
        event_ref = firebase_service.db.collection("events").document(event_id)
        event_doc = event_ref.get()
        if not event_doc.exists:
            raise HTTPException(status_code=404, detail="Event not found")

        event_data = event_doc.to_dict()
        if event_data.get("user_id") != current_user.get("uid"):
            raise HTTPException(status_code=403, detail="You do not have permission to modify this event")

        # 3. Check if vendor already added
        # Handle None values from Firebase (field exists but is null)
        existing_vendors = event_data.get("vendors") or []
        existing_vendor_ids = event_data.get("vendor_ids") or []
        
        if any(v.get("vendor_id") == vendor_id for v in existing_vendors):
            raise HTTPException(status_code=400, detail="Vendor already added to event")
        
        # 4. Create vendor object with metadata
        from datetime import datetime, timezone
        vendor_obj = {
            "vendor_id": vendor_id,
            "added_at": datetime.now(timezone.utc).isoformat(),
            "added_via": added_via,
            "status": "pending",
            "notes": ""
        }
        
        # Add optional fields
        if suggestion_score is not None:
            vendor_obj["suggestion_score"] = suggestion_score
        if suggestion_id:
            vendor_obj["suggestion_id"] = suggestion_id
        if estimated_cost_range:
            vendor_obj["estimated_cost_range"] = estimated_cost_range
        
        # 5. Update event
        updated_vendors = existing_vendors + [vendor_obj]
        updated_vendor_ids = list(set(existing_vendor_ids + [vendor_id]))
        
        # Determine selection method
        selection_method = event_data.get("vendor_selection_method", "manual")
        if added_via == "ai_suggestion" and selection_method == "manual":
            selection_method = "ai_suggested"
        elif added_via == "manual" and selection_method == "ai_suggested":
            selection_method = "hybrid"
        
        update_payload = {
            "vendors": updated_vendors,
            "vendor_ids": updated_vendor_ids,
            "vendor_selection_method": selection_method,
            "updated_at": firestore.SERVER_TIMESTAMP
        }
        
        event_ref.update(update_payload)
        
        # 6. Update vendor_suggestions status (mark vendor as accepted)
        if suggestion_id:
            try:
                await firebase_service.update_vendor_suggestion(
                    suggestion_id,
                    current_user.get("uid"),
                    {
                        "user_selected_vendors": firestore.ArrayUnion([vendor_id]),
                        "status": "accepted"
                    }
                )
            except Exception as e:
                logger.warning(f"Failed to update vendor suggestion status: {e}")
        
        # 7. Return saved vendor data
        return {
            "message": "Vendor saved to event",
            "event_id": event_id,
            "vendor_id": vendor_id,
            "vendor": {
                **vendor_obj,
                "vendor_name": vendor_data.get("name", "Unknown Vendor")
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to save vendor to event {event_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save vendor to event: {str(e)}")


@router.post("/vendors/{vendor_id}/notes")
async def add_or_update_vendor_note(vendor_id: str, payload: Dict[str, Any], current_user: Dict[str, Any] = Depends(get_current_user)):
    """Create or update a note for the current user on a given vendor.

    Payload: { "note": "text", "event_id": "optional-event-id" }
    """
    require_firebase()

    note_text = payload.get("note")
    event_id = payload.get("event_id")

    if note_text is None:
        raise HTTPException(status_code=400, detail="Missing 'note' in request body")

    try:
        # Verify vendor exists
        vendor_doc = firebase_service.db.collection("vendors").document(vendor_id).get()
        if not vendor_doc.exists:
            raise HTTPException(status_code=404, detail="Vendor not found")

        # Note document per-user inside vendor subcollection 'notes'
        # Store one document per user at vendors/{vendor_id}/notes/{user_uid}.
        # We do NOT store vendor_id inside the document since it's implicit from the path.
        notes_ref = firebase_service.db.collection("vendors").document(vendor_id).collection("notes").document(current_user.get("uid"))
        note_data = {
            "note": note_text,
            "user_id": current_user.get("uid"),
            "updated_at": firestore.SERVER_TIMESTAMP
        }

        # Only include event_id when provided by the client (keep it optional)
        if event_id:
            note_data["event_id"] = event_id

        # Use merge to create or update the per-user note
        notes_ref.set(note_data, merge=True)

        return {"message": "Note saved", "vendor_id": vendor_id, "user_id": current_user.get("uid")}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to save vendor note for {vendor_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to save vendor note")


@router.post("/events/{event_id}/vendors/suggest")
async def suggest_vendors_for_event(
    event_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get AI-powered vendor suggestions for an event.
    
    This endpoint:
    1. Retrieves the event data
    2. Uses AI to analyze event requirements
    3. Matches and ranks relevant vendors
    4. Persists suggestions to Firebase
    5. Returns suggested vendors with relevance scores
    
    Requires authentication and event ownership.
    """
    require_firebase()
    
    try:
        # Verify event exists and user owns it
        event_ref = firebase_service.db.collection("events").document(event_id)
        event_doc = event_ref.get()
        
        if not event_doc.exists:
            raise HTTPException(status_code=404, detail="Event not found")
        
        event_data_dict = event_doc.to_dict()
        if event_data_dict.get("user_id") != current_user.get("uid"):
            raise HTTPException(status_code=403, detail="You do not have permission to access this event")
        
        # Convert event data to EventExtractResponse format
        from app.models.schemas import EventExtractResponse, TimeInfo, Location, LocationNormalized
        
        event_response = EventExtractResponse(
            event_id=event_id,
            user_id=event_data_dict.get("user_id"),
            name=event_data_dict.get("name"),
            description=event_data_dict.get("description"),
            start_time=TimeInfo(
                value=event_data_dict.get("start_time", {}).get("value"),
                timezone=event_data_dict.get("start_time", {}).get("timezone", "UTC")
            ),
            all_day=event_data_dict.get("all_day", False),
            duration_minutes=event_data_dict.get("duration_minutes", 60),
            location=Location(
                raw=event_data_dict.get("location", {}).get("raw", "TBD"),
                normalized=LocationNormalized(**event_data_dict.get("location", {}).get("normalized", {}))
            ),
            attendees=event_data_dict.get("attendees", 0)
        )
        
        # Check if suggestions already exist and are recent (within last hour)
        existing_suggestion = await firebase_service.get_vendor_suggestion(event_id, current_user.get("uid"))
        if existing_suggestion:
            from datetime import datetime, timedelta, timezone
            created_at_str = existing_suggestion.get("created_at")
            if created_at_str:
                try:
                    created_at = datetime.fromisoformat(created_at_str.replace('Z', '+00:00'))
                    if datetime.now(timezone.utc) - created_at < timedelta(hours=1):
                        # Return cached suggestions
                        logger.info(f"Returning cached vendor suggestions for event {event_id}")
                        from app.models.schemas import VendorSuggestionsResponse, VendorSuggestion
                        
                        suggestions = [
                            VendorSuggestion(**sugg) for sugg in (existing_suggestion.get("suggestions") or [])
                        ]
                        
                        return VendorSuggestionsResponse(
                            suggestion_id=existing_suggestion.get("suggestion_id"),
                            event_id=event_id,
                            suggestions=suggestions,
                            generated_at=created_at_str,
                            requirements_analyzed=existing_suggestion.get("requirements", {})
                        )
                except Exception as e:
                    logger.warning(f"Error parsing cached suggestion timestamp: {e}")
        
        # Generate new suggestions using AI
        from app.services.vendor_suggester import VendorSuggester
        suggester = VendorSuggester()
        
        logger.info(f"Generating vendor suggestions for event {event_id}")
        suggestions, requirements = await suggester.suggest_vendors(event_id, event_response)
        
        # Prepare data for Firebase
        suggestion_data = {
            "event_id": event_id,
            "user_id": current_user.get("uid"),
            "requirements": requirements,
            "suggestions": [sugg.dict() for sugg in suggestions]
        }
        
        # Save to Firebase
        suggestion_id = await firebase_service.save_vendor_suggestion(suggestion_data)
        
        if not suggestion_id:
            logger.warning("Failed to save vendor suggestions to Firebase")
            suggestion_id = "temp_" + event_id
        
        # Update event with suggestion reference
        event_ref.update({
            "vendor_suggestion_id": suggestion_id,
            "vendor_selection_method": "ai_suggested",
            "updated_at": firestore.SERVER_TIMESTAMP
        })
        
        # Return response
        from app.models.schemas import VendorSuggestionsResponse
        from datetime import datetime, timezone
        
        return VendorSuggestionsResponse(
            suggestion_id=suggestion_id,
            event_id=event_id,
            suggestions=suggestions,
            generated_at=datetime.now(timezone.utc).isoformat(),
            requirements_analyzed=requirements
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to suggest vendors for event {event_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate vendor suggestions: {str(e)}")


@router.delete("/events/{event_id}/vendors/{vendor_id}")
async def remove_vendor_from_event(
    event_id: str,
    vendor_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Remove a vendor from an event.
    
    This endpoint:
    1. Verifies event ownership
    2. Removes vendor from both vendors[] and vendor_ids[] arrays
    3. Updates the event document in Firebase
    
    Requires authentication and event ownership.
    """
    require_firebase()
    
    try:
        # Verify event ownership
        event_ref = firebase_service.db.collection("events").document(event_id)
        event_doc = event_ref.get()
        
        if not event_doc.exists:
            raise HTTPException(status_code=404, detail="Event not found")
        
        event_data = event_doc.to_dict()
        if event_data.get("user_id") != current_user.get("uid"):
            raise HTTPException(status_code=403, detail="You do not have permission to modify this event")
        
        # Remove from both arrays
        existing_vendors = event_data.get("vendors") or []
        updated_vendors = [v for v in existing_vendors if v.get("vendor_id") != vendor_id]
        
        existing_vendor_ids = event_data.get("vendor_ids") or []
        updated_vendor_ids = [vid for vid in existing_vendor_ids if vid != vendor_id]
        
        # Check if vendor was actually in the arrays
        if len(updated_vendors) == len(existing_vendors) and len(updated_vendor_ids) == len(existing_vendor_ids):
            raise HTTPException(status_code=404, detail="Vendor not found in this event")
        
        # Update event in Firebase
        event_ref.update({
            "vendors": updated_vendors,
            "vendor_ids": updated_vendor_ids,
            "updated_at": firestore.SERVER_TIMESTAMP
        })
        
        logger.info(f"Removed vendor {vendor_id} from event {event_id}")
        
        return {
            "message": "Vendor removed from event",
            "event_id": event_id,
            "vendor_id": vendor_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to remove vendor {vendor_id} from event {event_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to remove vendor: {str(e)}")


@router.patch("/events/{event_id}/vendors/{vendor_id}/notes")
async def update_vendor_note(
    event_id: str,
    vendor_id: str,
    payload: Dict[str, Any],
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Update the note for a specific vendor in an event.
    
    This endpoint:
    1. Verifies event ownership
    2. Validates note length (max 1000 characters)
    3. Sanitizes input (trim whitespace)
    4. Updates the specific vendor's note in the vendors[] array
    5. Returns updated vendor object
    
    Payload: {
        "notes": "string up to 1000 characters"
    }
    """
    require_firebase()
    
    # Extract and validate note from payload
    notes = payload.get("notes")
    
    if notes is None:
        raise HTTPException(status_code=400, detail="Missing 'notes' in request body")
    
    # Validate note length
    if len(notes) > 1000:
        raise HTTPException(status_code=400, detail="Note must be 1000 characters or less")
    
    # Sanitize input (strip whitespace)
    notes = notes.strip()
    
    try:
        # Verify event exists and ownership
        event_ref = firebase_service.db.collection("events").document(event_id)
        event_doc = event_ref.get()
        
        if not event_doc.exists:
            raise HTTPException(status_code=404, detail="Event not found")
        
        event_data = event_doc.to_dict()
        if event_data.get("user_id") != current_user.get("uid"):
            raise HTTPException(status_code=403, detail="You do not have permission to modify this event")
        
        # Find and update the specific vendor in the vendors array
        vendors = event_data.get("vendors") or []
        vendor_found = False
        updated_vendor = None
        
        for vendor in vendors:
            if vendor.get("vendor_id") == vendor_id:
                vendor["notes"] = notes
                vendor_found = True
                updated_vendor = vendor
                break
        
        if not vendor_found:
            raise HTTPException(status_code=404, detail="Vendor not found in this event")
        
        # Update the event document in Firebase
        event_ref.update({
            "vendors": vendors,
            "updated_at": firestore.SERVER_TIMESTAMP
        })
        
        logger.info(f"Updated note for vendor {vendor_id} in event {event_id}")
        
        # Get vendor details for response
        vendor_doc = firebase_service.db.collection("vendors").document(vendor_id).get()
        vendor_data = vendor_doc.to_dict() if vendor_doc.exists else {}
        
        return {
            "message": "Vendor note updated successfully",
            "event_id": event_id,
            "vendor_id": vendor_id,
            "vendor": {
                **updated_vendor,
                "vendor_name": vendor_data.get("name", "Unknown Vendor"),
                "category": vendor_data.get("category", ""),
                "rating": vendor_data.get("rating", 0),
                "location": vendor_data.get("location"),
                "specialty": vendor_data.get("specialty")
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update vendor note for {vendor_id} in event {event_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update vendor note: {str(e)}")
