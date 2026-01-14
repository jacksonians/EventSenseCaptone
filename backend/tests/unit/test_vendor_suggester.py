"""
Unit tests for VendorSuggester service.

Tests the AI-powered vendor suggestion logic including:
- LLM requirement generation
- Vendor matching algorithm
- Scoring and ranking logic
- Fallback behavior
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime, timezone
from app.services.vendor_suggester import VendorSuggester
from app.models.schemas import EventExtractResponse, TimeInfo, Location, LocationNormalized
from app.models.openai_schemas import VendorSuggestionsOpenAI, VendorRequirementOpenAI


@pytest.fixture
def sample_event():
    """Create a sample event for testing."""
    return EventExtractResponse(
        event_id="test_event_123",
        user_id="test_user_456",
        name="Annual Tech Conference 2025",
        description="A large technology conference with keynote speakers, workshops, and networking",
        start_time=TimeInfo(
            value="2025-06-15T09:00:00Z",
            timezone="UTC"
        ),
        all_day=False,
        duration_minutes=480,
        location=Location(
            raw="Downtown Convention Center, San Francisco",
            normalized=LocationNormalized(
                venue="Convention Center",
                locality="San Francisco",
                region="CA",
                country="USA"
            )
        ),
        attendees=500
    )


@pytest.fixture
def sample_vendors():
    """Create sample vendor data for testing."""
    return [
        {
            "vendor_id": "vendor_1",
            "name": "Grand Vista Venues",
            "category": "venue",
            "rating": 4.8,
            "reviews": 124,
            "location": "Downtown",
            "specialty": "Corporate Events",
            "availability": "Available"
        },
        {
            "vendor_id": "vendor_2",
            "name": "Gourmet Catering Co.",
            "category": "catering",
            "rating": 4.9,
            "reviews": 89,
            "location": "Citywide",
            "specialty": "Fine Dining",
            "availability": "Available"
        },
        {
            "vendor_id": "vendor_3",
            "name": "Harmony Sound Systems",
            "category": "audio",
            "rating": 4.7,
            "reviews": 156,
            "location": "Metro Area",
            "specialty": "Live Events",
            "availability": "Available"
        },
        {
            "vendor_id": "vendor_4",
            "name": "Budget Venue Hall",
            "category": "venue",
            "rating": 3.8,
            "reviews": 45,
            "location": "Suburbs",
            "specialty": "Small Events",
            "availability": "Booked until March"
        }
    ]


@pytest.fixture
def mock_llm_response():
    """Create a mock LLM response."""
    return VendorSuggestionsOpenAI(
        vendor_categories=["venue", "catering", "audio"],
        requirements=[
            VendorRequirementOpenAI(
                category="venue",
                priority="essential",
                requirements=["Large capacity for 500+ attendees", "Professional AV setup"],
                budget_range="high",
                specialty_needed="Corporate Events"
            ),
            VendorRequirementOpenAI(
                category="catering",
                priority="recommended",
                requirements=["Full-service catering", "Multiple meal options"],
                budget_range="medium",
                specialty_needed=None
            ),
            VendorRequirementOpenAI(
                category="audio",
                priority="essential",
                requirements=["Conference sound system", "Microphones"],
                budget_range="medium",
                specialty_needed="Live Events"
            )
        ],
        reasoning="For a large tech conference, you'll need a professional venue, catering for attendees, and quality audio/visual equipment."
    )


class TestVendorSuggester:
    """Test suite for VendorSuggester service."""
    
    @pytest.mark.asyncio
    async def test_suggest_vendors_success(self, sample_event, sample_vendors, mock_llm_response):
        """Test successful vendor suggestion generation."""
        suggester = VendorSuggester()
        
        # Mock OpenAI client
        with patch.object(suggester, 'client') as mock_client:
            mock_completion = Mock()
            mock_completion.choices = [Mock(message=Mock(parsed=mock_llm_response))]
            mock_client.beta.chat.completions.parse = Mock(return_value=mock_completion)
            
            # Mock Firebase vendor fetch
            with patch.object(suggester, '_fetch_all_vendors', new_callable=AsyncMock) as mock_fetch:
                mock_fetch.return_value = sample_vendors
                
                # Execute
                suggestions, requirements = await suggester.suggest_vendors(
                    sample_event.event_id,
                    sample_event
                )
                
                # Assertions
                assert len(suggestions) > 0
                assert isinstance(suggestions[0].relevance_score, float)
                assert suggestions[0].relevance_score <= 100
                assert requirements["vendor_categories"] == ["venue", "catering", "audio"]
                
                # Verify suggestions are sorted by relevance
                for i in range(len(suggestions) - 1):
                    assert suggestions[i].relevance_score >= suggestions[i + 1].relevance_score
    
    @pytest.mark.asyncio
    async def test_generate_vendor_requirements_with_llm(self, sample_event, mock_llm_response):
        """Test LLM-based requirement generation."""
        suggester = VendorSuggester()
        
        with patch.object(suggester, 'client') as mock_client:
            mock_completion = Mock()
            mock_completion.choices = [Mock(message=Mock(parsed=mock_llm_response))]
            mock_client.beta.chat.completions.parse = Mock(return_value=mock_completion)
            
            result = await suggester._generate_vendor_requirements(sample_event)
            
            assert result.vendor_categories == ["venue", "catering", "audio"]
            assert len(result.requirements) == 3
            assert result.requirements[0].category == "venue"
            assert result.requirements[0].priority == "essential"
    
    @pytest.mark.asyncio
    async def test_generate_vendor_requirements_fallback(self, sample_event):
        """Test fallback when LLM is unavailable."""
        suggester = VendorSuggester()
        suggester.client = None  # Simulate no OpenAI client
        
        result = await suggester._generate_vendor_requirements(sample_event)
        
        # Should return fallback requirements
        assert len(result.vendor_categories) > 0
        assert len(result.requirements) > 0
        assert result.reasoning is not None
    
    def test_match_vendors_to_requirements(self, sample_vendors, mock_llm_response, sample_event):
        """Test vendor matching logic."""
        suggester = VendorSuggester()
        
        matched = suggester._match_vendors_to_requirements(
            sample_vendors,
            mock_llm_response,
            sample_event
        )
        
        # Should match vendors in required categories with rating >= 4.0
        assert len(matched) == 3  # venue_1, catering, audio (not venue_4 due to low rating)
        
        categories = [v["category"] for v in matched]
        assert "venue" in categories
        assert "catering" in categories
        assert "audio" in categories
    
    def test_rank_vendors_scoring_algorithm(self, sample_vendors, mock_llm_response, sample_event):
        """Test vendor scoring and ranking algorithm."""
        suggester = VendorSuggester()
        
        # Filter to only high-rated vendors
        filtered_vendors = [v for v in sample_vendors if v["rating"] >= 4.0]
        
        ranked = suggester._rank_vendors(
            filtered_vendors,
            mock_llm_response,
            sample_event
        )
        
        # Verify all have relevance scores
        for suggestion in ranked:
            assert 0 <= suggestion.relevance_score <= 100
            assert len(suggestion.match_reasons) > 0
        
        # Verify sorting by score
        scores = [s.relevance_score for s in ranked]
        assert scores == sorted(scores, reverse=True)
    
    def test_rank_vendors_category_match(self, sample_vendors, mock_llm_response, sample_event):
        """Test category matching in scoring."""
        suggester = VendorSuggester()
        
        filtered_vendors = [v for v in sample_vendors if v["rating"] >= 4.0]
        ranked = suggester._rank_vendors(filtered_vendors, mock_llm_response, sample_event)
        
        # Vendors in required categories should score at least 30 points for category match
        for suggestion in ranked:
            if suggestion.category in mock_llm_response.vendor_categories:
                assert suggestion.relevance_score >= 30
    
    def test_rank_vendors_specialty_match(self):
        """Test specialty matching bonus in scoring."""
        suggester = VendorSuggester()
        
        vendors = [{
            "vendor_id": "v1",
            "name": "Corporate Events Venue",
            "category": "venue",
            "rating": 4.8,
            "specialty": "Corporate Events",
            "location": "Downtown",
            "availability": "Available"
        }]
        
        requirements = VendorSuggestionsOpenAI(
            vendor_categories=["venue"],
            requirements=[
                VendorRequirementOpenAI(
                    category="venue",
                    priority="essential",
                    requirements=["Large capacity"],
                    budget_range="high",
                    specialty_needed="Corporate Events"
                )
            ],
            reasoning="Test"
        )
        
        event = EventExtractResponse(
            event_id="test",
            user_id="user",
            name="Event",
            description="Test",
            start_time=TimeInfo(value="2025-01-01T00:00:00Z", timezone="UTC"),
            all_day=False,
            duration_minutes=60,
            location=Location(raw="TBD", normalized=LocationNormalized()),
            attendees=100
        )
        
        ranked = suggester._rank_vendors(vendors, requirements, event)
        
        # Should get bonus for specialty match
        assert "Specialty:" in ranked[0].match_reasons[0] or "Corporate Events" in str(ranked[0].match_reasons)
    
    def test_rank_vendors_availability_scoring(self):
        """Test availability impact on scoring."""
        suggester = VendorSuggester()
        
        vendors = [
            {
                "vendor_id": "v1",
                "name": "Available Venue",
                "category": "venue",
                "rating": 4.5,
                "specialty": "Events",
                "location": "Downtown",
                "availability": "Available"
            },
            {
                "vendor_id": "v2",
                "name": "Booked Venue",
                "category": "venue",
                "rating": 4.5,
                "specialty": "Events",
                "location": "Downtown",
                "availability": "Booked until June"
            }
        ]
        
        requirements = VendorSuggestionsOpenAI(
            vendor_categories=["venue"],
            requirements=[
                VendorRequirementOpenAI(
                    category="venue",
                    priority="essential",
                    requirements=["Large capacity"],
                    budget_range="medium",
                    specialty_needed=None
                )
            ],
            reasoning="Test"
        )
        
        event = EventExtractResponse(
            event_id="test",
            user_id="user",
            name="Event",
            description="Test",
            start_time=TimeInfo(value="2025-01-01T00:00:00Z", timezone="UTC"),
            all_day=False,
            duration_minutes=60,
            location=Location(raw="TBD", normalized=LocationNormalized()),
            attendees=100
        )
        
        ranked = suggester._rank_vendors(vendors, requirements, event)
        
        # Available vendor should score higher
        available = next(s for s in ranked if s.vendor_id == "v1")
        booked = next(s for s in ranked if s.vendor_id == "v2")
        assert available.relevance_score > booked.relevance_score
    
    def test_limit_suggestions_per_category(self):
        """Test limiting suggestions per category."""
        suggester = VendorSuggester()
        
        from app.models.schemas import VendorSuggestion
        
        # Create 10 venue suggestions
        suggestions = [
            VendorSuggestion(
                vendor_id=f"v{i}",
                vendor_name=f"Venue {i}",
                category="venue",
                rating=4.5,
                relevance_score=100 - i,
                match_reasons=["Test"],
                estimated_cost_range="medium"
            )
            for i in range(10)
        ]
        
        # Add 3 catering suggestions
        suggestions.extend([
            VendorSuggestion(
                vendor_id=f"c{i}",
                vendor_name=f"Caterer {i}",
                category="catering",
                rating=4.5,
                relevance_score=90 - i,
                match_reasons=["Test"],
                estimated_cost_range="medium"
            )
            for i in range(3)
        ])
        
        filtered = suggester._limit_suggestions_per_category(suggestions, max_per_category=5)
        
        # Should have max 5 venues and 3 catering
        venue_count = sum(1 for s in filtered if s.category == "venue")
        catering_count = sum(1 for s in filtered if s.category == "catering")
        
        assert venue_count == 5
        assert catering_count == 3
    
    def test_fallback_requirements_based_on_attendees(self):
        """Test fallback requirements generation based on event size."""
        suggester = VendorSuggester()
        
        # Small event
        small_event = EventExtractResponse(
            event_id="test",
            user_id="user",
            name="Small Meetup",
            description="Coffee meetup",
            start_time=TimeInfo(value="2025-01-01T00:00:00Z", timezone="UTC"),
            all_day=False,
            duration_minutes=60,
            location=Location(raw="TBD", normalized=LocationNormalized()),
            attendees=5
        )
        
        result = suggester._get_fallback_requirements(small_event)
        assert "venue" in result.vendor_categories
        assert "catering" not in result.vendor_categories  # Too small for catering
        
        # Large event
        large_event = EventExtractResponse(
            event_id="test",
            user_id="user",
            name="Large Conference",
            description="Annual conference",
            start_time=TimeInfo(value="2025-01-01T00:00:00Z", timezone="UTC"),
            all_day=False,
            duration_minutes=480,
            location=Location(raw="TBD", normalized=LocationNormalized()),
            attendees=200
        )
        
        result = suggester._get_fallback_requirements(large_event)
        assert "venue" in result.vendor_categories
        assert "catering" in result.vendor_categories
    
    @pytest.mark.asyncio
    async def test_fetch_all_vendors_firebase_unavailable(self):
        """Test vendor fetching when Firebase is unavailable."""
        suggester = VendorSuggester()
        
        with patch('app.services.vendor_suggester.firebase_service') as mock_firebase:
            mock_firebase.is_initialized = False
            
            vendors = await suggester._fetch_all_vendors()
            
            assert vendors == []
    
    @pytest.mark.asyncio
    async def test_fetch_all_vendors_success(self, sample_vendors):
        """Test successful vendor fetching from Firebase."""
        suggester = VendorSuggester()
        
        with patch('app.services.vendor_suggester.firebase_service') as mock_firebase:
            mock_firebase.is_initialized = True
            
            # Mock Firestore stream
            mock_docs = []
            for vendor in sample_vendors:
                mock_doc = Mock()
                mock_doc.id = vendor["vendor_id"]
                mock_doc.to_dict = Mock(return_value=vendor)
                mock_docs.append(mock_doc)
            
            mock_firebase.db.collection.return_value.stream.return_value = mock_docs
            
            vendors = await suggester._fetch_all_vendors()
            
            assert len(vendors) == len(sample_vendors)
            assert all("vendor_id" in v for v in vendors)
    
    def test_requirements_to_dict_conversion(self, mock_llm_response):
        """Test converting requirements to dictionary for storage."""
        suggester = VendorSuggester()
        
        result = suggester._requirements_to_dict(mock_llm_response)
        
        assert "vendor_categories" in result
        assert "requirements" in result
        assert "reasoning" in result
        assert isinstance(result["requirements"], list)
        assert len(result["requirements"]) == 3
        assert result["requirements"][0]["category"] == "venue"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

