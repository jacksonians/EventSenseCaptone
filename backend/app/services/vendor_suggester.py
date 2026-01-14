"""
AI-powered vendor suggestion service for event planning.
"""
import json
import math
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple
from app.models.schemas import EventExtractResponse, VendorSuggestion
from app.models.openai_schemas import VendorSuggestionsOpenAI, VendorRequirementOpenAI
from openai import OpenAI
from app.domain.prompts import SUGGEST_VENDORS_PROMPT
from app.core.config import settings
from app.services.firebase_service import firebase_service
import httpx
import logging

logger = logging.getLogger(__name__)


class VendorSuggester:
    """AI-powered vendor suggestion service"""
    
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
                    logger.warning(f"Failed to initialize OpenAI client: {e3}. Service disabled.")
                    self.client = None
    
    async def suggest_vendors(
        self, 
        event_id: str, 
        event_data: EventExtractResponse
    ) -> Tuple[List[VendorSuggestion], Dict[str, Any]]:
        """
        Main orchestration method to suggest vendors for an event.
        
        Args:
            event_id: The event ID
            event_data: Complete event data
            
        Returns:
            Tuple of (list of vendor suggestions, requirements analyzed)
        """
        try:
            logger.info(f"Starting vendor suggestion for event {event_id}")
            
            # Step 1: Generate vendor requirements using LLM
            requirements_analysis = await self._generate_vendor_requirements(event_data)
            logger.info(f"Generated requirements: {requirements_analysis.vendor_categories}")
            
            # Step 2: Get all vendors from Firebase
            all_vendors = await self._fetch_all_vendors()
            logger.info(f"Fetched {len(all_vendors)} vendors from Firebase")
            
            if not all_vendors:
                logger.warning("No vendors available in database")
                return [], self._requirements_to_dict(requirements_analysis)
            
            # Step 3: Match vendors to requirements
            matched_vendors = self._match_vendors_to_requirements(
                all_vendors,
                requirements_analysis,
                event_data
            )
            logger.info(f"Matched {len(matched_vendors)} vendors")
            
            # Step 4: Rank and score vendors
            ranked_suggestions = self._rank_vendors(
                matched_vendors,
                requirements_analysis,
                event_data
            )
            logger.info(f"Ranked to {len(ranked_suggestions)} final suggestions")
            
            requirements_dict = self._requirements_to_dict(requirements_analysis)
            
            return ranked_suggestions, requirements_dict
            
        except Exception as e:
            logger.error(f"Error suggesting vendors: {e}", exc_info=True)
            raise
    
    async def _generate_vendor_requirements(
        self, 
        event_data: EventExtractResponse
    ) -> VendorSuggestionsOpenAI:
        """
        Use LLM to analyze event and generate vendor requirements.
        
        Args:
            event_data: Event information
            
        Returns:
            VendorSuggestionsOpenAI with requirements
        """
        if not self.client:
            logger.error("OpenAI client not initialized")
            # Return default requirements
            return self._get_fallback_requirements(event_data)
        
        try:
            # Format the prompt with event data
            prompt = SUGGEST_VENDORS_PROMPT.format(
                name=event_data.name,
                description=event_data.description,
                location=event_data.location.raw if event_data.location else "TBD",
                attendees=event_data.attendees,
                duration_minutes=event_data.duration_minutes,
                start_time=event_data.start_time.value if event_data.start_time else "TBD"
            )
            
            # Call OpenAI with structured output
            completion = self.client.beta.chat.completions.parse(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert event planning consultant."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format=VendorSuggestionsOpenAI
            )
            
            requirements = completion.choices[0].message.parsed
            logger.info(f"LLM generated requirements for {len(requirements.requirements)} categories")
            
            return requirements
            
        except Exception as e:
            logger.error(f"Error calling OpenAI for vendor suggestions: {e}")
            # Fallback to simple requirements
            return self._get_fallback_requirements(event_data)
    
    def _get_fallback_requirements(self, event_data: EventExtractResponse) -> VendorSuggestionsOpenAI:
        """
        Generate basic vendor requirements without LLM as fallback.
        
        Args:
            event_data: Event information
            
        Returns:
            Basic VendorSuggestionsOpenAI
        """
        # Simple heuristics based on attendee count
        attendees = event_data.attendees
        
        requirements = []
        categories = []
        
        # Always suggest venue for events with attendees
        if attendees > 0:
            categories.append("venue")
            requirements.append(VendorRequirementOpenAI(
                category="venue",
                priority="essential",
                requirements=[
                    f"Capacity for {attendees} attendees",
                    "Professional event space"
                ],
                budget_range="medium",
                specialty_needed=None
            ))
        
        # Suggest catering for events with 10+ attendees
        if attendees >= 10:
            categories.append("catering")
            requirements.append(VendorRequirementOpenAI(
                category="catering",
                priority="recommended",
                requirements=[
                    f"Service for {attendees} people",
                    "Professional catering service"
                ],
                budget_range="medium",
                specialty_needed=None
            ))
        
        return VendorSuggestionsOpenAI(
            vendor_categories=categories,
            requirements=requirements,
            reasoning="Basic recommendations based on event size and type."
        )
    
    async def _fetch_all_vendors(self) -> List[Dict[str, Any]]:
        """
        Fetch all vendors from Firebase.
        
        Returns:
            List of vendor dictionaries
        """
        if not firebase_service.is_initialized:
            logger.warning("Firebase not initialized, cannot fetch vendors")
            return []
        
        try:
            vendors_ref = firebase_service.db.collection("vendors")
            docs = vendors_ref.stream()
            
            vendors = []
            for doc in docs:
                vendor_data = doc.to_dict()
                vendor_data["vendor_id"] = doc.id
                vendors.append(vendor_data)
            
            return vendors
            
        except Exception as e:
            logger.error(f"Error fetching vendors from Firebase: {e}")
            return []
    
    def _match_vendors_to_requirements(
        self,
        vendors: List[Dict[str, Any]],
        requirements: VendorSuggestionsOpenAI,
        event_data: EventExtractResponse
    ) -> List[Dict[str, Any]]:
        """
        Filter vendors that match the requirements.
        
        Args:
            vendors: All available vendors
            requirements: LLM-generated requirements
            event_data: Event information
            
        Returns:
            List of vendors that match requirements
        """
        matched = []
        required_categories = set(requirements.vendor_categories)
        
        for vendor in vendors:
            vendor_category = vendor.get("category", "").lower()
            
            # Check if vendor's category is in required categories
            if vendor_category in required_categories:
                # Additional filtering
                rating = vendor.get("rating", 0)
                availability = vendor.get("availability", "").lower()
                
                # Filter: minimum rating of 4.0
                if rating >= 4.0:
                    # Prefer available vendors, but include others if needed
                    matched.append(vendor)
        
        return matched
    
    def _rank_vendors(
        self,
        vendors: List[Dict[str, Any]],
        requirements: VendorSuggestionsOpenAI,
        event_data: EventExtractResponse
    ) -> List[VendorSuggestion]:
        """
        Score and rank vendors by relevance.
        
        Scoring factors (0-100 scale):
        - Category Match: 30 points
        - Specialty Match: 25 points
        - Location Proximity: 20 points
        - Rating: 15 points
        - Availability: 10 points
        
        Args:
            vendors: Matched vendors
            requirements: Requirements analysis
            event_data: Event information
            
        Returns:
            List of VendorSuggestion objects sorted by relevance
        """
        suggestions = []
        
        # Create a map of requirements by category
        req_map = {req.category: req for req in requirements.requirements}
        
        for vendor in vendors:
            score = 0
            match_reasons = []
            
            vendor_category = vendor.get("category", "").lower()
            vendor_rating = vendor.get("rating", 0)
            vendor_specialty = vendor.get("specialty", "")
            vendor_location = vendor.get("location", "")
            vendor_availability = vendor.get("availability", "").lower()
            
            # 1. Category Match (30 points)
            if vendor_category in requirements.vendor_categories:
                score += 30
                match_reasons.append(f"Matches required category: {vendor_category}")
            
            # 2. Specialty Match (25 points)
            requirement = req_map.get(vendor_category)
            if requirement and requirement.specialty_needed:
                if requirement.specialty_needed.lower() in vendor_specialty.lower():
                    score += 25
                    match_reasons.append(f"Specialty: {vendor_specialty}")
                else:
                    score += 10  # Partial credit for having a specialty
            else:
                score += 15  # Base points if no specific specialty required
            
            # 3. Location Proximity (20 points)
            event_location = event_data.location.raw.lower() if event_data.location else ""
            if event_location and event_location != "tbd":
                # Simple location matching (can be enhanced with geocoding)
                if any(loc_part in vendor_location.lower() for loc_part in event_location.split()):
                    score += 20
                    match_reasons.append(f"Near event location: {vendor_location}")
                else:
                    score += 5  # Base points for having a location
            else:
                score += 10  # Neutral score if event location not specified
            
            # 4. Rating (15 points - normalized)
            rating_score = (vendor_rating / 5.0) * 15
            score += rating_score
            if vendor_rating >= 4.7:
                match_reasons.append(f"Highly rated: {vendor_rating}★")
            
            # 5. Availability (10 points)
            if "available" in vendor_availability:
                score += 10
                match_reasons.append("Currently available")
            elif "limited" in vendor_availability:
                score += 5
            elif "booked" not in vendor_availability:
                score += 3
            
            # Determine estimated cost range based on requirement or default
            cost_range = "medium"
            if requirement:
                cost_range = requirement.budget_range
            
            # Create vendor suggestion
            suggestion = VendorSuggestion(
                vendor_id=vendor.get("vendor_id", ""),
                vendor_name=vendor.get("name", "Unknown"),
                category=vendor_category,
                rating=vendor_rating,
                relevance_score=round(score, 2),
                match_reasons=match_reasons,
                estimated_cost_range=cost_range,
                location=vendor_location,
                specialty=vendor_specialty,
                availability=vendor.get("availability")
            )
            
            suggestions.append(suggestion)
        
        # Sort by relevance score (ascending - lowest to highest)
        suggestions.sort(key=lambda x: x.relevance_score, reverse=False)
        
        # Return top 3-5 per category
        return self._limit_suggestions_per_category(suggestions, max_per_category=5)
    
    def _limit_suggestions_per_category(
        self, 
        suggestions: List[VendorSuggestion],
        max_per_category: int = 5
    ) -> List[VendorSuggestion]:
        """
        Limit the number of suggestions per category.
        
        Args:
            suggestions: All suggestions sorted by relevance
            max_per_category: Maximum suggestions per category
            
        Returns:
            Filtered list of suggestions
        """
        category_counts = {}
        filtered = []
        
        for suggestion in suggestions:
            count = category_counts.get(suggestion.category, 0)
            if count < max_per_category:
                filtered.append(suggestion)
                category_counts[suggestion.category] = count + 1
        
        return filtered
    
    def _requirements_to_dict(self, requirements: VendorSuggestionsOpenAI) -> Dict[str, Any]:
        """Convert VendorSuggestionsOpenAI to dictionary for storage."""
        return {
            "vendor_categories": requirements.vendor_categories,
            "requirements": [
                {
                    "category": req.category,
                    "priority": req.priority,
                    "requirements": req.requirements,
                    "budget_range": req.budget_range,
                    "specialty_needed": req.specialty_needed
                }
                for req in requirements.requirements
            ],
            "reasoning": requirements.reasoning
        }

