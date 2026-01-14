from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class EventExtractRequest(BaseModel):
    text: str
    time_now: str  # ISO format datetime string

class TimeInfo(BaseModel):
    value: str  # ISO format datetime string
    timezone: str

class LocationNormalized(BaseModel):
    venue: Optional[str] = None
    street: Optional[str] = None
    locality: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class Location(BaseModel):
    raw: str
    normalized: LocationNormalized

class EventVendor(BaseModel):
    """Vendor saved to an event with metadata."""
    vendor_id: str
    added_at: str  # ISO datetime
    added_via: str  # "ai_suggestion", "manual", "collaborator"
    suggestion_score: Optional[float] = None  # If from AI
    status: str = "pending"  # "pending", "confirmed", "contacted", "booked", "cancelled"
    notes: Optional[str] = None
    estimated_cost_range: Optional[str] = None

class EventExtractResponse(BaseModel):
    event_id: str
    user_id: str
    name: str
    description: str
    start_time: TimeInfo
    all_day: bool
    duration_minutes: int
    location: Location
    attendees: int
    # Optional list of vendor IDs associated with this event (saved/registered vendors)
    vendor_ids: Optional[List[str]] = None
    # Rich vendor objects with metadata (new enhanced format)
    vendors: Optional[List[EventVendor]] = None
    # List of collaborator user IDs who have access to this event
    collaborators: Optional[List[str]] = None

# Checklist and Timeline Models
class ChecklistItem(BaseModel):
    id: str
    title: str
    status: str  # "pending", "in-progress", "completed"
    priority: str  # "low", "medium", "high", "critical"
    due_date: Optional[str] = None  # ISO format datetime string
    estimated_duration_hours: Optional[float] = None
    category: str  # "venue", "catering", "marketing", "logistics", "technology", "staffing", "budget"
    assignee: Optional[str] = None
    dependencies: Optional[List[str]] = None  # List of other task IDs this depends on

class TimelineEvent(BaseModel):
    id: str
    title: str
    start_time: str  # ISO format datetime string
    duration_minutes: int
    category: str  # "preparation", "setup", "event", "cleanup"
    location: Optional[str] = None
    responsible_party: Optional[str] = None
    checklist_items: Optional[List[str]] = None  # List of related checklist item IDs

class EventChecklist(BaseModel):
    checklist_id: str
    event_id: str
    user_id: str
    created_at: str  # ISO format datetime string
    updated_at: str  # ISO format datetime string
    items: List[ChecklistItem]
    timeline: List[TimelineEvent]
    total_tasks: int
    completed_tasks: int
    progress_percentage: float

# Separate schedule document (distinct from checklist timeline)
class EventSchedule(BaseModel):
    schedule_id: str
    event_id: str
    user_id: str
    created_at: str  # ISO format datetime string
    updated_at: str  # ISO format datetime string
    items: List[TimelineEvent]

class ScheduleUpdateRequest(BaseModel):
    items: List[TimelineEvent]

class ChecklistGenerateRequest(BaseModel):
    event_id: str
    user_id: str
    event_data: EventExtractResponse  # The event data to generate checklist from

class ChecklistGenerateResponse(BaseModel):
    success: bool
    checklist: Optional[EventChecklist] = None
    message: Optional[str] = None

# Event Update Models
class EventUpdateRequest(BaseModel):
    """Request model for updating an existing event. All fields are optional."""
    name: Optional[str] = None
    description: Optional[str] = None
    start_time: Optional[TimeInfo] = None
    all_day: Optional[bool] = None
    duration_minutes: Optional[int] = None
    location: Optional[Location] = None
    attendees: Optional[int] = None
    status: Optional[str] = None  # "planning", "confirmed", "in-progress", "completed", "cancelled"
    # Allow updating vendor lists on an event
    vendor_ids: Optional[List[str]] = None
    # Allow updating collaborators on an event
    collaborators: Optional[List[str]] = None

class ChecklistUpdateRequest(BaseModel):
    """Request model for updating checklist items."""
    items: Optional[List[ChecklistItem]] = None
    timeline: Optional[List[TimelineEvent]] = None

class ChecklistItemStatusUpdateRequest(BaseModel):
    """Request model for updating a single checklist item's status."""
    status: str  # "pending", "in-progress", "completed"

# Vendor Suggestion Models
class VendorSuggestion(BaseModel):
    """Individual vendor suggestion with relevance scoring."""
    vendor_id: str
    vendor_name: str
    category: str
    rating: float
    relevance_score: float  # 0-100 scale
    match_reasons: List[str]  # Why this vendor was suggested
    estimated_cost_range: str  # "low", "medium", "high"
    location: Optional[str] = None
    specialty: Optional[str] = None
    availability: Optional[str] = None

class VendorSuggestionsResponse(BaseModel):
    """Response model for AI vendor suggestions."""
    suggestion_id: str  # Firebase document ID
    event_id: str
    suggestions: List[VendorSuggestion]
    generated_at: str  # ISO format datetime string
    requirements_analyzed: Dict[str, Any]  # The requirements that led to these suggestions

class VendorNoteUpdateRequest(BaseModel):
    """Request model for updating a vendor's note."""
    notes: str
    
    def validate_notes(self):
        """Validate note length and sanitize."""
        if len(self.notes) > 1000:
            raise ValueError('Note must be 1000 characters or less')
        return self.notes.strip()

