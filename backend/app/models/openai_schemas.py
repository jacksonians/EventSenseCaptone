from pydantic import BaseModel
from typing import Optional

class TimeInfoOpenAI(BaseModel):
    value: str  # ISO format datetime string
    timezone: str

class LocationNormalizedOpenAI(BaseModel):
    venue: Optional[str] = None
    street: Optional[str] = None
    locality: Optional[str] = None
    region: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class LocationOpenAI(BaseModel):
    raw: str
    normalized: LocationNormalizedOpenAI

class EventExtractOpenAI(BaseModel):
    """Pydantic model for OpenAI structured output"""
    name: str
    description: str
    start_time: TimeInfoOpenAI
    all_day: bool
    duration_minutes: int
    location: LocationOpenAI
    attendees: int

# Checklist Generation OpenAI Schemas
class ChecklistItemOpenAI(BaseModel):
    """OpenAI structured output for checklist items"""
    id: str
    title: str
    priority: str  # "low", "medium", "high", "critical"
    due_date: str  # ISO format datetime string
    estimated_duration_hours: float
    category: str  # "venue", "catering", "marketing", "logistics", "technology", "staffing", "budget"
    assignee: str
    dependencies: list[str]  # List of other task IDs this depends on

class TimelineEventOpenAI(BaseModel):
    """OpenAI structured output for timeline events"""
    id: str
    title: str
    start_time: str  # ISO format datetime string
    duration_minutes: int
    category: str  # "preparation", "setup", "event", "cleanup"
    location: str
    responsible_party: str
    checklist_items: list[str]  # List of related checklist item IDs

class EventChecklistOpenAI(BaseModel):
    """OpenAI structured output for complete event checklist"""
    items: list[ChecklistItemOpenAI]
    timeline: list[TimelineEventOpenAI]

# Vendor Suggestion OpenAI Schemas
class VendorRequirementOpenAI(BaseModel):
    """OpenAI structured output for vendor requirements per category"""
    category: str  # "venue", "catering", "audio", "decoration", "photography", "transport"
    priority: str  # "essential", "recommended", "optional"
    requirements: list[str]  # Specific requirements for this category
    budget_range: str  # "low", "medium", "high"
    specialty_needed: Optional[str] = None  # Specific specialty required

class VendorSuggestionsOpenAI(BaseModel):
    """OpenAI structured output for vendor suggestions analysis"""
    vendor_categories: list[str]  # List of needed vendor categories
    requirements: list[VendorRequirementOpenAI]  # Detailed requirements per category
    reasoning: str  # Brief explanation for the recommendations
