import json
from datetime import datetime, timezone
from typing import Dict, Any
from app.models.schemas import EventExtractRequest, EventExtractResponse, TimeInfo, Location, LocationNormalized
from app.models.openai_schemas import EventExtractOpenAI
from openai import OpenAI
from app.domain.prompts import EXTRACT_EVENT_PROMPT
from app.core.config import settings
import httpx

class EventExtractor:
    """AI-powered event extraction from natural language text"""
    
    def __init__(self):
        self.prompt = EXTRACT_EVENT_PROMPT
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
                self.client = OpenAI(api_key=settings.OPENAI_API_KEY, timeout=30.0)

    async def extract_event(self, request: EventExtractRequest, user_id: str) -> EventExtractResponse:
        """Extract event information from natural language text using OpenAI structured output"""
        try:
            # Use OpenAI's structured output with response_format
            completion = self.client.beta.chat.completions.parse(
                model="gpt-5-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at extracting event information from natural language text. Extract the event details and return them in the exact structure specified."
                    },
                    {
                        "role": "user",
                        "content": f"Extract event information from this text: {request.text}"
                    }
                ],
                response_format=EventExtractOpenAI
            )
            
            # Get the parsed response directly
            extracted_event = completion.choices[0].message.parsed
            
            # event_id will be set to Firestore document ID after saving
            
            # Convert to our API response format
            event_response = EventExtractResponse(
                event_id="",  # Will be set to Firestore doc ID after save
                user_id=user_id,
                name=extracted_event.name,
                description=extracted_event.description,
                start_time=TimeInfo(
                    value=extracted_event.start_time.value,
                    timezone=extracted_event.start_time.timezone
                ),
                all_day=extracted_event.all_day,
                duration_minutes=extracted_event.duration_minutes,
                location=Location(
                    raw=extracted_event.location.raw,
                    normalized=LocationNormalized(
                        venue=extracted_event.location.normalized.venue,
                        street=extracted_event.location.normalized.street,
                        locality=extracted_event.location.normalized.locality,
                        region=extracted_event.location.normalized.region,
                        country=extracted_event.location.normalized.country,
                        latitude=extracted_event.location.normalized.latitude,
                        longitude=extracted_event.location.normalized.longitude
                    )
                ),
                attendees=extracted_event.attendees
            )
            
            return event_response
            
        except Exception as e:
            # Return a default response in case of error
            current_time = datetime.now(timezone.utc).isoformat()
            
            return EventExtractResponse(
                event_id="",  # Will be set to Firestore doc ID after save
                user_id=user_id,
                name="Event Extraction Failed",
                description=f"Failed to extract event details: {str(e)}",
                start_time=TimeInfo(
                    value=current_time,
                    timezone="UTC"
                ),
                all_day=False,
                duration_minutes=60,
                location=Location(
                    raw="TBD",
                    normalized=LocationNormalized()
                ),
                attendees=0
            )
    