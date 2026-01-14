"""Schedule endpoints for creating/updating event schedules separately from checklists."""
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from datetime import datetime, timezone
from app.middleware.auth import get_current_user, require_firebase
from app.services.firebase_service import firebase_service
from app.models.schemas import EventSchedule, TimelineEvent, ScheduleUpdateRequest
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/events/{event_id}/schedule", response_model=EventSchedule)
async def get_event_schedule(event_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Retrieve schedule for an event (creates empty schedule if none exists)."""
    require_firebase()
    try:
        schedule_doc = await firebase_service.get_event_schedule(event_id, current_user["uid"])
        if not schedule_doc:
            # Create empty schedule document
            now = datetime.now(timezone.utc).isoformat()
            schedule_data = {
                "schedule_id": "",  # placeholder until saved
                "event_id": event_id,
                "user_id": current_user["uid"],
                "created_at": now,
                "updated_at": now,
                "items": []
            }
            new_id = await firebase_service.save_schedule(schedule_data)
            if new_id:
                schedule_data["schedule_id"] = new_id
                await firebase_service.update_schedule(new_id, current_user["uid"], {"schedule_id": new_id})
            return EventSchedule(**schedule_data)
        # map firestore doc into model
        # Handle None values from Firebase
        now_items = schedule_doc.get("items") or []
        def _to_iso(val):
            try:
                # Firestore timestamp objects have to_datetime()
                if hasattr(val, "to_datetime"):
                    return val.to_datetime().astimezone(timezone.utc).isoformat()
                if isinstance(val, datetime):
                    return val.astimezone(timezone.utc).isoformat()
                return str(val)
            except Exception:
                return datetime.now(timezone.utc).isoformat()
        schedule = EventSchedule(
            schedule_id=schedule_doc.get("id"),
            event_id=schedule_doc.get("event_id"),
            user_id=schedule_doc.get("user_id"),
            created_at=_to_iso(schedule_doc.get("created_at", datetime.now(timezone.utc).isoformat())),
            updated_at=_to_iso(schedule_doc.get("updated_at", datetime.now(timezone.utc).isoformat())),
            items=[TimelineEvent(**i) for i in now_items]
        )
        return schedule
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve schedule: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve schedule")

@router.put("/events/{event_id}/schedule", response_model=EventSchedule)
async def update_event_schedule(
    event_id: str,
    update_request: ScheduleUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Replace schedule items for an event (creates schedule if missing)."""
    require_firebase()
    try:
        schedule_doc = await firebase_service.get_event_schedule(event_id, current_user["uid"])
        now_iso = datetime.now(timezone.utc).isoformat()
        if not schedule_doc:
            # create new schedule
            schedule_data = {
                "schedule_id": "",
                "event_id": event_id,
                "user_id": current_user["uid"],
                "created_at": now_iso,
                "updated_at": now_iso,
                "items": [item.dict() for item in update_request.items]
            }
            new_id = await firebase_service.save_schedule(schedule_data)
            if new_id:
                schedule_data["schedule_id"] = new_id
                await firebase_service.update_schedule(new_id, current_user["uid"], {"schedule_id": new_id})
            return EventSchedule(
                schedule_id=schedule_data["schedule_id"],
                event_id=event_id,
                user_id=current_user["uid"],
                created_at=schedule_data["created_at"],
                updated_at=schedule_data["updated_at"],
                items=[TimelineEvent(**i) for i in schedule_data["items"]]
            )
        # update existing schedule
        success = await firebase_service.update_schedule(schedule_doc.get("id"), current_user["uid"], {
            "items": [item.dict() for item in update_request.items]
        })
        if not success:
            raise HTTPException(status_code=404, detail="Schedule not found or permission denied")
        # refetch
        updated_doc = await firebase_service.get_event_schedule(event_id, current_user["uid"])
        def _to_iso(val):
            try:
                if hasattr(val, "to_datetime"):
                    return val.to_datetime().astimezone(timezone.utc).isoformat()
                if isinstance(val, datetime):
                    return val.astimezone(timezone.utc).isoformat()
                return str(val)
            except Exception:
                return now_iso
        return EventSchedule(
            schedule_id=updated_doc.get("id"),
            event_id=updated_doc.get("event_id"),
            user_id=updated_doc.get("user_id"),
            created_at=_to_iso(updated_doc.get("created_at", now_iso)),
            updated_at=_to_iso(updated_doc.get("updated_at", now_iso)),
            items=[TimelineEvent(**i) for i in (updated_doc.get("items") or [])]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update schedule: {e}")
        raise HTTPException(status_code=500, detail="Failed to update schedule")
