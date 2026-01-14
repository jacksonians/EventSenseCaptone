import json
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from app.models.schemas import (
    EventExtractResponse, 
    EventChecklist, 
    ChecklistItem, 
    TimelineEvent,
    ChecklistGenerateRequest,
    ChecklistGenerateResponse
)
from app.models.openai_schemas import EventChecklistOpenAI
from openai import OpenAI
from app.core.config import settings
import httpx
import logging

logger = logging.getLogger(__name__)

class ChecklistGenerator:
    """AI-powered checklist and timeline generation for events"""
    
    def __init__(self):
        self.client = None
        try:
            # Create a custom httpx client without proxy configuration
            http_client = httpx.Client()
            self.client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                http_client=http_client
            )
        except Exception as e:
            # Fallback: try without custom http_client
            try:
                self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
            except Exception as e2:
                # Last resort: create client with minimal configuration
                try:
                    self.client = OpenAI(api_key=settings.OPENAI_API_KEY, timeout=30.0)
                except Exception as e3:
                    # If all else fails, set client to None (for testing without API key)
                    logger.warning(f"Failed to initialize OpenAI client: {e3}. Running in test mode.")
                    self.client = None

    def _validate_event_data(self, event_data: EventExtractResponse) -> tuple[bool, str]:
        """Validate event data and return (is_valid, error_message)"""
        try:
            # Check if event data is None
            if not event_data:
                return False, "Event data is None"
            
            # Check if start_time exists and has a value
            if not hasattr(event_data, 'start_time') or not event_data.start_time:
                return False, "Event start_time is missing"
            
            if not hasattr(event_data.start_time, 'value') or not event_data.start_time.value:
                return False, "Event start_time.value is empty"
            
            # Check if start_time.value is a valid ISO format string
            if not isinstance(event_data.start_time.value, str) or event_data.start_time.value.strip() == "":
                return False, "Event start_time.value is not a valid string"
            
            # Try to parse the date to ensure it's valid
            try:
                # Handle both 'Z' and '+00:00' timezone formats
                date_str = event_data.start_time.value.replace('Z', '+00:00')
                datetime.fromisoformat(date_str)
            except (ValueError, AttributeError) as e:
                return False, f"Event start_time.value is not a valid ISO format: {str(e)}"
            
            # Check other required fields
            if not hasattr(event_data, 'name') or not event_data.name or event_data.name.strip() == "":
                return False, "Event name is missing or empty"
            
            if not hasattr(event_data, 'description') or not event_data.description:
                return False, "Event description is missing"
            
            if not hasattr(event_data, 'duration_minutes') or not isinstance(event_data.duration_minutes, int) or event_data.duration_minutes <= 0:
                return False, "Event duration_minutes is missing or invalid"
            
            if not hasattr(event_data, 'attendees') or not isinstance(event_data.attendees, int) or event_data.attendees < 0:
                return False, "Event attendees is missing or invalid"
            
            return True, ""
            
        except Exception as e:
            return False, f"Unexpected error validating event data: {str(e)}"

    def _create_fallback_event_data(self, original_event_data: EventExtractResponse) -> EventExtractResponse:
        """Create a fallback event data with safe defaults when validation fails"""
        current_time = datetime.now(timezone.utc).isoformat()
        
        # Use original data where possible, with safe fallbacks
        fallback_name = getattr(original_event_data, 'name', 'Untitled Event')
        if not fallback_name or fallback_name.strip() == "":
            fallback_name = "Untitled Event"
        
        fallback_description = getattr(original_event_data, 'description', 'Event details not available')
        if not fallback_description or fallback_description.strip() == "":
            fallback_description = "Event details not available"
        
        fallback_duration = getattr(original_event_data, 'duration_minutes', 60)
        if not isinstance(fallback_duration, int) or fallback_duration <= 0:
            fallback_duration = 60
        
        fallback_attendees = getattr(original_event_data, 'attendees', 10)
        if not isinstance(fallback_attendees, int) or fallback_attendees < 0:
            fallback_attendees = 10
        
        fallback_all_day = getattr(original_event_data, 'all_day', False)
        if not isinstance(fallback_all_day, bool):
            fallback_all_day = False
        
        # Create fallback location
        fallback_location_raw = "TBD"
        if hasattr(original_event_data, 'location') and original_event_data.location:
            if hasattr(original_event_data.location, 'raw') and original_event_data.location.raw:
                fallback_location_raw = original_event_data.location.raw
        
        from app.models.schemas import TimeInfo, Location, LocationNormalized
        
        return EventExtractResponse(
            event_id=getattr(original_event_data, 'event_id', ""),  # Will be set to Firestore doc ID
            user_id=getattr(original_event_data, 'user_id', 'unknown'),
            name=fallback_name,
            description=fallback_description,
            start_time=TimeInfo(
                value=current_time,  # Use current time as fallback
                timezone="UTC"
            ),
            all_day=fallback_all_day,
            duration_minutes=fallback_duration,
            location=Location(
                raw=fallback_location_raw,
                normalized=LocationNormalized()
            ),
            attendees=fallback_attendees
        )

    def _safe_parse_event_date(self, event_data: EventExtractResponse) -> datetime:
        """Safely parse event date with fallback to current time"""
        try:
            if not event_data or not event_data.start_time or not event_data.start_time.value:
                logger.warning("Event start_time is missing, using current time as fallback")
                return datetime.now(timezone.utc)
            
            # Handle both 'Z' and '+00:00' timezone formats
            date_str = event_data.start_time.value.replace('Z', '+00:00')
            parsed_date = datetime.fromisoformat(date_str)
            
            # Ensure the date is timezone-aware
            if parsed_date.tzinfo is None:
                parsed_date = parsed_date.replace(tzinfo=timezone.utc)
            
            return parsed_date
            
        except (ValueError, AttributeError, TypeError) as e:
            logger.warning(f"Failed to parse event date '{getattr(event_data.start_time, 'value', 'None')}': {e}. Using current time as fallback.")
            return datetime.now(timezone.utc)

    def _create_checklist_prompt(self, event_data: EventExtractResponse) -> str:
        """Create a comprehensive prompt for checklist generation"""
        event_date = self._safe_parse_event_date(event_data)
        days_until_event = (event_date - datetime.now(timezone.utc)).days
        
        return f"""
You are an expert event planner with 15+ years of experience organizing successful events. 
Generate a comprehensive checklist and timeline for the following event:

EVENT DETAILS:
- Name: {event_data.name}
- Description: {event_data.description}
- Date: {event_data.start_time.value}
- Duration: {event_data.duration_minutes} minutes
- All Day: {event_data.all_day}
- Location: {event_data.location.raw}
- Expected Attendees: {event_data.attendees}
- Days until event: {days_until_event}

REQUIREMENTS:
1. Generate 10 checklist items
2. Each checklist item should have:
   - A clear, actionable title
   - Appropriate priority level (low, medium, high, critical)
   - Realistic due date based on the event date and task complexity
   - Estimated duration in hours
   - Category (venue, catering, marketing, logistics, technology, staffing, budget)
   - Suggested assignee role
   - Dependencies on other tasks

3. Create a timeline with key milestones:
   - Preparation phase (weeks/months before)
   - Setup phase (days before)
   - Event day activities
   - Cleanup phase (after event)

4. Consider the event type, size, and complexity:
   - For events with {event_data.attendees} attendees, consider appropriate venue size, catering needs, and logistics
   - For {event_data.duration_minutes}-minute events, plan appropriate breaks and activities
   - Consider the location type and any special requirements

5. Make tasks realistic and actionable for event planners
6. Include both high-level strategic tasks and detailed operational tasks
7. Ensure proper sequencing and dependencies between tasks

Generate a comprehensive, professional checklist that would help any event planner successfully execute this event.
"""

    async def generate_checklist(self, request: ChecklistGenerateRequest) -> ChecklistGenerateResponse:
        """Generate AI-powered checklist and timeline for an event"""
        try:
            # Validate the request
            if not request:
                return ChecklistGenerateResponse(
                    success=False,
                    checklist=None,
                    message="Checklist generation request is None"
                )
            
            if not request.event_data:
                return ChecklistGenerateResponse(
                    success=False,
                    checklist=None,
                    message="Event data is missing from request"
                )
            
            # Validate event data
            is_valid, validation_error = self._validate_event_data(request.event_data)
            if not is_valid:
                logger.warning(f"Event data validation failed: {validation_error}. Creating fallback event data.")
                # Create fallback event data with safe defaults
                request.event_data = self._create_fallback_event_data(request.event_data)
            
            # Create the prompt
            prompt = self._create_checklist_prompt(request.event_data)
            
            # Use OpenAI's structured output with error handling
            if self.client is None:
                logger.warning("OpenAI client not available, using fallback checklist")
                fallback_checklist = self._create_fallback_checklist(request)
                if fallback_checklist:
                    return ChecklistGenerateResponse(
                        success=True,
                        checklist=fallback_checklist,
                        message="Generated fallback checklist (OpenAI client not available)"
                    )
                else:
                    return ChecklistGenerateResponse(
                        success=False,
                        checklist=None,
                        message="Failed to generate fallback checklist"
                    )
            
            try:
                completion = self.client.beta.chat.completions.parse(
                    model="gpt-4o-mini",  # Use a more reliable model
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert event planner. Generate comprehensive checklists and timelines for events. Always provide detailed, actionable tasks with proper sequencing and dependencies."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    response_format=EventChecklistOpenAI
                )
                
                # Validate the completion response
                if not completion or not completion.choices or len(completion.choices) == 0:
                    raise Exception("OpenAI API returned empty response")
                
                # Get the parsed response
                ai_checklist = completion.choices[0].message.parsed
                
                if not ai_checklist:
                    raise Exception("OpenAI API returned invalid parsed response")
                
            except Exception as e:
                logger.error(f"OpenAI API call failed: {str(e)}")
                return ChecklistGenerateResponse(
                    success=False,
                    checklist=None,
                    message=f"Failed to generate checklist via AI: {str(e)}"
                )
            
            # checklist_id will be set to Firestore document ID after saving
            current_time = datetime.now(timezone.utc).isoformat()
            
            # Convert OpenAI response to our schema with validation
            checklist_items = []
            item_counter = 0
            if hasattr(ai_checklist, 'items') and ai_checklist.items:
                for item in ai_checklist.items:
                    try:
                        # Validate and sanitize item data
                        item_counter += 1
                        safe_id = getattr(item, 'id', f"item_{item_counter}")
                        safe_title = getattr(item, 'title', 'Untitled Task')
                        safe_priority = getattr(item, 'priority', 'medium')
                        safe_due_date = getattr(item, 'due_date', None)
                        safe_duration = getattr(item, 'estimated_duration_hours', 1.0)
                        safe_category = getattr(item, 'category', 'logistics')
                        safe_assignee = getattr(item, 'assignee', 'TBD')
                        safe_dependencies = getattr(item, 'dependencies', [])
                        
                        # Ensure dependencies is a list
                        if not isinstance(safe_dependencies, list):
                            safe_dependencies = []
                        
                        checklist_items.append(ChecklistItem(
                            id=safe_id,
                            title=safe_title,
                            status="pending",
                            priority=safe_priority,
                            due_date=safe_due_date,
                            estimated_duration_hours=safe_duration,
                            category=safe_category,
                            assignee=safe_assignee,
                            dependencies=safe_dependencies
                        ))
                    except Exception as e:
                        logger.warning(f"Failed to process checklist item: {e}. Skipping item.")
                        continue
            
            # If no items were created, create a default item
            if not checklist_items:
                logger.warning("No checklist items generated, creating default item")
                checklist_items.append(ChecklistItem(
                    id="item_default",
                    title="Plan event details",
                    status="pending",
                    priority="high",
                    due_date=None,
                    estimated_duration_hours=2.0,
                    category="logistics",
                    assignee="Event Planner",
                    dependencies=[]
                ))
            
            timeline_events = []
            timeline_counter = 0
            if hasattr(ai_checklist, 'timeline') and ai_checklist.timeline:
                for event in ai_checklist.timeline:
                    try:
                        # Validate and sanitize timeline event data
                        timeline_counter += 1
                        safe_id = getattr(event, 'id', f"timeline_{timeline_counter}")
                        safe_title = getattr(event, 'title', 'Event Activity')
                        safe_start_time = getattr(event, 'start_time', datetime.now(timezone.utc).isoformat())
                        safe_duration = getattr(event, 'duration_minutes', 60)
                        safe_category = getattr(event, 'category', 'preparation')
                        safe_location = getattr(event, 'location', 'TBD')
                        safe_responsible = getattr(event, 'responsible_party', 'TBD')
                        safe_checklist_items = getattr(event, 'checklist_items', [])
                        
                        # Ensure checklist_items is a list
                        if not isinstance(safe_checklist_items, list):
                            safe_checklist_items = []
                        
                        timeline_events.append(TimelineEvent(
                            id=safe_id,
                            title=safe_title,
                            start_time=safe_start_time,
                            duration_minutes=safe_duration,
                            category=safe_category,
                            location=safe_location,
                            responsible_party=safe_responsible,
                            checklist_items=safe_checklist_items
                        ))
                    except Exception as e:
                        logger.warning(f"Failed to process timeline event: {e}. Skipping event.")
                        continue
            
            # Calculate progress metrics
            total_tasks = len(checklist_items)
            completed_tasks = 0  # All start as pending
            progress_percentage = 0.0
            
            # Create the final checklist
            event_checklist = EventChecklist(
                checklist_id="",  # Will be set to Firestore doc ID after save
                event_id=request.event_id,
                user_id=request.user_id,
                created_at=current_time,
                updated_at=current_time,
                items=checklist_items,
                timeline=timeline_events,
                total_tasks=total_tasks,
                completed_tasks=completed_tasks,
                progress_percentage=progress_percentage
            )
            
            return ChecklistGenerateResponse(
                success=True,
                checklist=event_checklist,
                message="Checklist generated successfully"
            )
            
        except Exception as e:
            logger.error(f"Error generating checklist: {str(e)}")
            
            # Try to create a basic fallback checklist
            try:
                logger.info("Attempting to create fallback checklist")
                fallback_checklist = self._create_fallback_checklist(request)
                if fallback_checklist:
                    return ChecklistGenerateResponse(
                        success=True,
                        checklist=fallback_checklist,
                        message="Generated basic fallback checklist due to AI error"
                    )
            except Exception as fallback_error:
                logger.error(f"Failed to create fallback checklist: {fallback_error}")
            
            return ChecklistGenerateResponse(
                success=False,
                checklist=None,
                message=f"Failed to generate checklist: {str(e)}"
            )

    def _create_fallback_checklist(self, request: ChecklistGenerateRequest) -> Optional[EventChecklist]:
        """Create a basic fallback checklist when AI generation fails"""
        try:
            current_time = datetime.now(timezone.utc).isoformat()
            
            # Create basic checklist items
            basic_items = [
                ChecklistItem(
                    id="item_1",
                    title="Confirm event details",
                    status="pending",
                    priority="high",
                    due_date=None,
                    estimated_duration_hours=1.0,
                    category="logistics",
                    assignee="Event Planner",
                    dependencies=[]
                ),
                ChecklistItem(
                    id="item_2",
                    title="Book venue",
                    status="pending",
                    priority="high",
                    due_date=None,
                    estimated_duration_hours=2.0,
                    category="venue",
                    assignee="Event Planner",
                    dependencies=[]
                ),
                ChecklistItem(
                    id="item_3",
                    title="Send invitations",
                    status="pending",
                    priority="medium",
                    due_date=None,
                    estimated_duration_hours=1.5,
                    category="marketing",
                    assignee="Event Planner",
                    dependencies=[]
                ),
                ChecklistItem(
                    id="item_4",
                    title="Arrange catering",
                    status="pending",
                    priority="medium",
                    due_date=None,
                    estimated_duration_hours=2.0,
                    category="catering",
                    assignee="Event Planner",
                    dependencies=[]
                ),
                ChecklistItem(
                    id="item_5",
                    title="Set up equipment",
                    status="pending",
                    priority="medium",
                    due_date=None,
                    estimated_duration_hours=1.0,
                    category="technology",
                    assignee="Event Staff",
                    dependencies=[]
                )
            ]
            
            # Create basic timeline
            basic_timeline = [
                TimelineEvent(
                    id="timeline_1",
                    title="Event Preparation",
                    start_time=current_time,
                    duration_minutes=120,
                    category="preparation",
                    location="TBD",
                    responsible_party="Event Team",
                    checklist_items=[item.id for item in basic_items]
                )
            ]
            
            return EventChecklist(
                checklist_id="",  # Will be set to Firestore doc ID after save
                event_id=request.event_id,
                user_id=request.user_id,
                created_at=current_time,
                updated_at=current_time,
                items=basic_items,
                timeline=basic_timeline,
                total_tasks=len(basic_items),
                completed_tasks=0,
                progress_percentage=0.0
            )
            
        except Exception as e:
            logger.error(f"Failed to create fallback checklist: {e}")
            return None

    async def update_checklist_item_status(
        self, 
        checklist_id: str, 
        item_id: str, 
        new_status: str,
        user_id: str
    ) -> bool:
        """Update the status of a specific checklist item"""
        try:
            # This would typically update the database
            # For now, we'll just return success
            # In a real implementation, you'd update Firebase/Firestore
            logger.info(f"Updated checklist {checklist_id}, item {item_id} to status {new_status}")
            return True
        except Exception as e:
            logger.error(f"Error updating checklist item status: {str(e)}")
            return False

    async def get_checklist(self, checklist_id: str, user_id: str) -> EventChecklist:
        """Retrieve a specific checklist by ID"""
        try:
            # This would typically fetch from database
            # For now, we'll return None to indicate not found
            # In a real implementation, you'd fetch from Firebase/Firestore
            raise Exception("Checklist retrieval not implemented yet")
        except Exception as e:
            logger.error(f"Error retrieving checklist: {str(e)}")
            raise e
