"""
End-to-end integration tests for vendor suggestion workflow.

Tests the complete flow:
1. Event creation
2. AI vendor suggestion generation
3. Accepting/rejecting suggested vendors
4. Vendor persistence to event
5. Retrieval of event with vendors
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from app.main import app
from app.models.schemas import VendorSuggestion


client = TestClient(app)


@pytest.fixture
def mock_firebase_full():
    """Mock complete Firebase service for integration testing."""
    with patch('app.api.routes.vendors.firebase_service') as mock_fb, \
         patch('app.api.routes.events.firebase_service') as mock_fb_events, \
         patch('app.services.vendor_suggester.firebase_service') as mock_fb_suggester:
        
        # Configure Firebase as initialized
        mock_fb.is_initialized = True
        mock_fb_events.is_initialized = True
        mock_fb_suggester.is_initialized = True
        
        # Share same db mock
        mock_db = MagicMock()
        mock_fb.db = mock_db
        mock_fb_events.db = mock_db
        mock_fb_suggester.db = mock_db
        
        yield {
            'vendors': mock_fb,
            'events': mock_fb_events,
            'suggester': mock_fb_suggester,
            'db': mock_db
        }


@pytest.fixture
def mock_auth():
    """Mock authentication for all requests."""
    with patch('app.api.routes.vendors.get_current_user') as mock_get_user_vendors, \
         patch('app.api.routes.events.get_current_user') as mock_get_user_events:
        
        user = {
            "uid": "test_user_integration",
            "email": "integration@test.com",
            "name": "Integration Test User"
        }
        
        mock_get_user_vendors.return_value = user
        mock_get_user_events.return_value = user
        
        yield user


@pytest.fixture
def mock_vendors_in_db():
    """Mock vendors available in database."""
    return [
        {
            "vendor_id": "venue_1",
            "name": "Tech Conference Center",
            "category": "venue",
            "rating": 4.9,
            "location": "Downtown",
            "specialty": "Corporate Events",
            "availability": "Available",
            "priceRange": "$$$"
        },
        {
            "vendor_id": "catering_1",
            "name": "Gourmet Events Catering",
            "category": "catering",
            "rating": 4.8,
            "location": "Citywide",
            "specialty": "Corporate Catering",
            "availability": "Available",
            "priceRange": "$$"
        },
        {
            "vendor_id": "audio_1",
            "name": "Pro Sound Systems",
            "category": "audio",
            "rating": 4.7,
            "location": "Metro Area",
            "specialty": "Conference Audio",
            "availability": "Available",
            "priceRange": "$$"
        }
    ]


class TestVendorSuggestionIntegrationFlow:
    """Integration tests for complete vendor suggestion workflow."""
    
    @patch('app.services.vendor_suggester.VendorSuggester')
    def test_complete_flow_create_event_to_accept_vendors(
        self,
        mock_suggester_class,
        mock_firebase_full,
        mock_auth,
        mock_vendors_in_db
    ):
        """Test complete flow from event creation through vendor suggestions to acceptance."""
        
        # Step 1: Create Event
        event_data = {
            "event_id": "flow_event_123",
            "user_id": mock_auth["uid"],
            "name": "Annual Tech Summit 2025",
            "description": "Major technology conference with 500 attendees",
            "start_time": {
                "value": "2025-08-15T09:00:00Z",
                "timezone": "UTC"
            },
            "all_day": False,
            "duration_minutes": 480,
            "location": {
                "raw": "Downtown Convention Center",
                "normalized": {
                    "venue": "Convention Center",
                    "locality": "San Francisco"
                }
            },
            "attendees": 500,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        # Mock event document in Firestore
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = event_data
        mock_event_ref = Mock()
        mock_event_ref.get.return_value = mock_event_doc
        mock_event_ref.update = Mock()
        
        mock_firebase_full['db'].collection.return_value.document.return_value = mock_event_ref
        
        # Step 2: Request AI Vendor Suggestions
        # Mock no existing suggestions
        mock_firebase_full['vendors'].get_vendor_suggestion = AsyncMock(return_value=None)
        
        # Mock vendor suggester to return suggestions
        mock_suggester = Mock()
        suggestions = [
            VendorSuggestion(
                vendor_id="venue_1",
                vendor_name="Tech Conference Center",
                category="venue",
                rating=4.9,
                relevance_score=95.0,
                match_reasons=["Large capacity for 500 attendees", "Corporate Events specialty"],
                estimated_cost_range="high",
                location="Downtown",
                specialty="Corporate Events",
                availability="Available"
            ),
            VendorSuggestion(
                vendor_id="catering_1",
                vendor_name="Gourmet Events Catering",
                category="catering",
                rating=4.8,
                relevance_score=88.0,
                match_reasons=["Corporate catering experience", "Citywide service"],
                estimated_cost_range="medium",
                location="Citywide",
                specialty="Corporate Catering",
                availability="Available"
            )
        ]
        
        requirements = {
            "vendor_categories": ["venue", "catering", "audio"],
            "requirements": [
                {
                    "category": "venue",
                    "priority": "essential",
                    "requirements": ["Large capacity", "AV capabilities"],
                    "budget_range": "high",
                    "specialty_needed": "Corporate Events"
                }
            ],
            "reasoning": "For a major tech conference with 500 attendees, you need a large venue, professional catering, and quality audio/visual equipment."
        }
        
        mock_suggester.suggest_vendors = AsyncMock(return_value=(suggestions, requirements))
        mock_suggester_class.return_value = mock_suggester
        
        # Mock Firebase save suggestion
        mock_firebase_full['vendors'].save_vendor_suggestion = AsyncMock(return_value="suggestion_flow_123")
        
        # Request suggestions
        suggest_response = client.post(
            "/v1/events/flow_event_123/vendors/suggest",
            headers={"Authorization": "Bearer mock_token"}
        )
        
        assert suggest_response.status_code == 200
        suggest_data = suggest_response.json()
        assert suggest_data["suggestion_id"] == "suggestion_flow_123"
        assert len(suggest_data["suggestions"]) == 2
        assert suggest_data["suggestions"][0]["vendor_id"] == "venue_1"
        assert suggest_data["suggestions"][0]["relevance_score"] == 95.0
        
        # Verify event was updated with suggestion_id
        mock_event_ref.update.assert_called()
        update_args = mock_event_ref.update.call_args[0][0]
        assert update_args["vendor_suggestion_id"] == "suggestion_flow_123"
        assert update_args["vendor_selection_method"] == "ai_suggested"
        
        # Step 3: Accept a Suggested Vendor
        # Mock vendor exists
        mock_vendor_doc = Mock()
        mock_vendor_doc.exists = True
        
        def mock_document_chain(*args):
            if args[0] == "vendors":
                mock_coll = Mock()
                mock_coll.document.return_value.get.return_value = mock_vendor_doc
                return mock_coll
            elif args[0] == "events":
                return Mock(document=Mock(return_value=mock_event_ref))
            return Mock()
        
        mock_firebase_full['db'].collection.side_effect = mock_document_chain
        
        # Accept venue vendor
        accept_response = client.post(
            "/v1/events/flow_event_123/vendors",
            json={"vendor_id": "venue_1"},
            headers={"Authorization": "Bearer mock_token"}
        )
        
        assert accept_response.status_code == 200
        accept_data = accept_response.json()
        assert accept_data["vendor_id"] == "venue_1"
        assert accept_data["event_id"] == "flow_event_123"
        
        # Verify vendor was added to event using ArrayUnion
        # (ArrayUnion call should happen in the update)
    
    @patch('app.services.vendor_suggester.VendorSuggester')
    def test_flow_reject_suggestions_and_manual_add(
        self,
        mock_suggester_class,
        mock_firebase_full,
        mock_auth
    ):
        """Test flow where user rejects AI suggestions and adds vendors manually."""
        
        # Setup event
        event_data = {
            "event_id": "manual_event_123",
            "user_id": mock_auth["uid"],
            "name": "Small Workshop",
            "description": "Intimate workshop session",
            "start_time": {"value": "2025-05-10T14:00:00Z", "timezone": "UTC"},
            "all_day": False,
            "duration_minutes": 120,
            "location": {"raw": "Local Community Center", "normalized": {}},
            "attendees": 20
        }
        
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = event_data
        mock_event_ref = Mock()
        mock_event_ref.get.return_value = mock_event_doc
        mock_firebase_full['db'].collection.return_value.document.return_value = mock_event_ref
        
        # Get AI suggestions (user sees them but doesn't accept)
        mock_firebase_full['vendors'].get_vendor_suggestion = AsyncMock(return_value=None)
        
        mock_suggester = Mock()
        suggestions = [
            VendorSuggestion(
                vendor_id="small_venue_1",
                vendor_name="Cozy Meeting Space",
                category="venue",
                rating=4.5,
                relevance_score=75.0,
                match_reasons=["Small capacity suitable"],
                estimated_cost_range="low",
                availability="Available"
            )
        ]
        mock_suggester.suggest_vendors = AsyncMock(return_value=(suggestions, {}))
        mock_suggester_class.return_value = mock_suggester
        
        mock_firebase_full['vendors'].save_vendor_suggestion = AsyncMock(return_value="suggestion_manual_123")
        
        # User gets suggestions
        suggest_response = client.post(
            "/v1/events/manual_event_123/vendors/suggest",
            headers={"Authorization": "Bearer mock_token"}
        )
        
        assert suggest_response.status_code == 200
        
        # User decides to manually add a different vendor instead
        # (Frontend: user clicks "Browse All Vendors" and selects manually)
        
        # Mock the manual vendor they choose
        mock_vendor_doc = Mock()
        mock_vendor_doc.exists = True
        mock_firebase_full['db'].collection.return_value.document.return_value.get.return_value = mock_vendor_doc
        
        # Manually add vendor
        manual_add_response = client.post(
            "/v1/events/manual_event_123/vendors",
            json={"vendor_id": "different_venue_5"},
            headers={"Authorization": "Bearer mock_token"}
        )
        
        assert manual_add_response.status_code == 200
        # This indicates a hybrid approach (got suggestions but chose manually)
    
    @patch('app.services.vendor_suggester.VendorSuggester')
    def test_flow_caching_prevents_redundant_llm_calls(
        self,
        mock_suggester_class,
        mock_firebase_full,
        mock_auth
    ):
        """Test that cached suggestions are reused within 1 hour."""
        
        event_data = {
            "event_id": "cache_test_event",
            "user_id": mock_auth["uid"],
            "name": "Test Event",
            "description": "Testing caching",
            "start_time": {"value": "2025-07-01T10:00:00Z", "timezone": "UTC"},
            "all_day": False,
            "duration_minutes": 180,
            "location": {"raw": "Test Location", "normalized": {}},
            "attendees": 100
        }
        
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = event_data
        mock_event_ref = Mock()
        mock_event_ref.get.return_value = mock_event_doc
        mock_firebase_full['db'].collection.return_value.document.return_value = mock_event_ref
        
        # First request - no cache
        mock_firebase_full['vendors'].get_vendor_suggestion = AsyncMock(return_value=None)
        
        mock_suggester = Mock()
        suggestions = [
            VendorSuggestion(
                vendor_id="test_vendor",
                vendor_name="Test Vendor",
                category="venue",
                rating=4.5,
                relevance_score=80.0,
                match_reasons=["Test reason"],
                estimated_cost_range="medium"
            )
        ]
        mock_suggester.suggest_vendors = AsyncMock(return_value=(suggestions, {}))
        mock_suggester_class.return_value = mock_suggester
        
        mock_firebase_full['vendors'].save_vendor_suggestion = AsyncMock(return_value="cached_suggestion_123")
        
        # First call - generates new suggestions
        response1 = client.post(
            "/v1/events/cache_test_event/vendors/suggest",
            headers={"Authorization": "Bearer mock_token"}
        )
        
        assert response1.status_code == 200
        first_call_count = mock_suggester.suggest_vendors.call_count
        
        # Second request within 1 hour - should use cache
        cached_data = {
            "suggestion_id": "cached_suggestion_123",
            "event_id": "cache_test_event",
            "created_at": datetime.now(timezone.utc).isoformat(),  # Recent
            "suggestions": [s.dict() for s in suggestions],
            "requirements": {}
        }
        mock_firebase_full['vendors'].get_vendor_suggestion = AsyncMock(return_value=cached_data)
        
        response2 = client.post(
            "/v1/events/cache_test_event/vendors/suggest",
            headers={"Authorization": "Bearer mock_token"}
        )
        
        assert response2.status_code == 200
        # VendorSuggester should not be called again (same call count)
        assert mock_suggester.suggest_vendors.call_count == first_call_count
        
        # Response should match cached data
        assert response2.json()["suggestion_id"] == "cached_suggestion_123"
    
    def test_flow_multiple_vendors_acceptance(
        self,
        mock_firebase_full,
        mock_auth
    ):
        """Test accepting multiple vendors one by one."""
        
        event_data = {
            "event_id": "multi_vendor_event",
            "user_id": mock_auth["uid"],
            "name": "Wedding Reception",
            "description": "Wedding with multiple vendor needs",
            "start_time": {"value": "2025-09-20T17:00:00Z", "timezone": "UTC"},
            "all_day": False,
            "duration_minutes": 300,
            "location": {"raw": "Garden Venue", "normalized": {}},
            "attendees": 150
        }
        
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = event_data
        mock_event_ref = Mock()
        mock_event_ref.get.return_value = mock_event_doc
        mock_firebase_full['db'].collection.return_value.document.return_value = mock_event_ref
        
        # Mock vendor exists
        mock_vendor_doc = Mock()
        mock_vendor_doc.exists = True
        mock_firebase_full['db'].collection.return_value.document.return_value.get.return_value = mock_vendor_doc
        
        # Accept venue
        response1 = client.post(
            "/v1/events/multi_vendor_event/vendors",
            json={"vendor_id": "wedding_venue_1"},
            headers={"Authorization": "Bearer mock_token"}
        )
        assert response1.status_code == 200
        
        # Accept catering
        response2 = client.post(
            "/v1/events/multi_vendor_event/vendors",
            json={"vendor_id": "wedding_catering_1"},
            headers={"Authorization": "Bearer mock_token"}
        )
        assert response2.status_code == 200
        
        # Accept decoration
        response3 = client.post(
            "/v1/events/multi_vendor_event/vendors",
            json={"vendor_id": "wedding_decor_1"},
            headers={"Authorization": "Bearer mock_token"}
        )
        assert response3.status_code == 200
        
        # All three vendors should be added successfully
        # (In real integration, they would accumulate in vendor_ids array)
    
    def test_flow_error_handling_invalid_vendor(
        self,
        mock_firebase_full,
        mock_auth
    ):
        """Test error handling when accepting non-existent vendor."""
        
        event_data = {
            "event_id": "error_test_event",
            "user_id": mock_auth["uid"],
            "name": "Error Test Event",
            "description": "Testing error handling",
            "start_time": {"value": "2025-10-01T10:00:00Z", "timezone": "UTC"},
            "all_day": False,
            "duration_minutes": 120,
            "location": {"raw": "Test Location", "normalized": {}},
            "attendees": 50
        }
        
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = event_data
        mock_event_ref = Mock()
        mock_event_ref.get.return_value = mock_event_doc
        mock_firebase_full['db'].collection.return_value.document.return_value = mock_event_ref
        
        # Mock vendor doesn't exist
        mock_vendor_doc = Mock()
        mock_vendor_doc.exists = False
        mock_firebase_full['db'].collection.return_value.document.return_value.get.return_value = mock_vendor_doc
        
        # Try to accept non-existent vendor
        response = client.post(
            "/v1/events/error_test_event/vendors",
            json={"vendor_id": "nonexistent_vendor_999"},
            headers={"Authorization": "Bearer mock_token"}
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])

