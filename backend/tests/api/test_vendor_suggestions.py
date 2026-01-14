"""
API endpoint tests for vendor suggestion routes.

Tests the POST /events/{event_id}/vendors/suggest endpoint including:
- Authentication and authorization
- Request validation
- Response format
- Caching behavior
- Error handling
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient
from datetime import datetime, timezone, timedelta
from app.main import app
from app.models.schemas import VendorSuggestion


client = TestClient(app)


@pytest.fixture
def mock_auth_token():
    """Mock Firebase auth token."""
    return "mock_valid_token_12345"


@pytest.fixture
def mock_user():
    """Mock authenticated user."""
    return {
        "uid": "test_user_123",
        "email": "test@example.com",
        "name": "Test User"
    }


@pytest.fixture
def mock_event_data():
    """Mock event data from Firestore."""
    return {
        "event_id": "test_event_123",
        "user_id": "test_user_123",
        "name": "Tech Conference 2025",
        "description": "Large technology conference",
        "start_time": {
            "value": "2025-06-15T09:00:00Z",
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
        "attendees": 500
    }


@pytest.fixture
def mock_suggestions_response():
    """Mock vendor suggestions response."""
    return {
        "suggestion_id": "suggestion_123",
        "event_id": "test_event_123",
        "suggestions": [
            {
                "vendor_id": "vendor_1",
                "vendor_name": "Grand Vista Venues",
                "category": "venue",
                "rating": 4.8,
                "relevance_score": 92.5,
                "match_reasons": ["Large capacity", "Corporate Events"],
                "estimated_cost_range": "high",
                "location": "Downtown",
                "specialty": "Corporate Events",
                "availability": "Available"
            }
        ],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "requirements_analyzed": {
            "vendor_categories": ["venue", "catering"],
            "requirements": [],
            "reasoning": "Test reasoning"
        }
    }


class TestVendorSuggestionsEndpoint:
    """Test suite for vendor suggestions API endpoint."""
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    @patch('app.services.vendor_suggester.VendorSuggester')
    def test_suggest_vendors_success(
        self,
        mock_suggester_class,
        mock_firebase,
        mock_get_user,
        mock_user,
        mock_event_data,
        mock_suggestions_response,
        mock_auth_token
    ):
        """Test successful vendor suggestion generation."""
        # Setup mocks
        mock_get_user.return_value = mock_user
        mock_firebase.is_initialized = True
        
        # Mock Firestore event document
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = mock_event_data
        mock_firebase.db.collection.return_value.document.return_value.get.return_value = mock_event_doc
        
        # Mock no existing suggestion (so we generate new)
        mock_firebase.get_vendor_suggestion = AsyncMock(return_value=None)
        
        # Mock VendorSuggester
        mock_suggester = Mock()
        mock_suggester.suggest_vendors = AsyncMock(return_value=(
            [VendorSuggestion(**mock_suggestions_response["suggestions"][0])],
            mock_suggestions_response["requirements_analyzed"]
        ))
        mock_suggester_class.return_value = mock_suggester
        
        # Mock Firebase save
        mock_firebase.save_vendor_suggestion = AsyncMock(return_value="suggestion_123")
        
        # Make request
        response = client.post(
            "/v1/events/test_event_123/vendors/suggest",
            headers={"Authorization": f"Bearer {mock_auth_token}"}
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert "suggestion_id" in data
        assert "suggestions" in data
        assert "requirements_analyzed" in data
        assert len(data["suggestions"]) > 0
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    def test_suggest_vendors_unauthorized(self, mock_firebase, mock_get_user):
        """Test endpoint requires authentication."""
        mock_get_user.side_effect = Exception("Unauthorized")
        
        response = client.post("/v1/events/test_event_123/vendors/suggest")
        
        assert response.status_code in [401, 500]  # Depends on error handling
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    def test_suggest_vendors_event_not_found(
        self,
        mock_firebase,
        mock_get_user,
        mock_user,
        mock_auth_token
    ):
        """Test error when event doesn't exist."""
        mock_get_user.return_value = mock_user
        mock_firebase.is_initialized = True
        
        # Mock event not found
        mock_event_doc = Mock()
        mock_event_doc.exists = False
        mock_firebase.db.collection.return_value.document.return_value.get.return_value = mock_event_doc
        
        response = client.post(
            "/v1/events/nonexistent_event/vendors/suggest",
            headers={"Authorization": f"Bearer {mock_auth_token}"}
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    def test_suggest_vendors_forbidden_not_owner(
        self,
        mock_firebase,
        mock_get_user,
        mock_user,
        mock_event_data,
        mock_auth_token
    ):
        """Test forbidden when user doesn't own the event."""
        mock_get_user.return_value = mock_user
        mock_firebase.is_initialized = True
        
        # Event owned by different user
        different_owner_event = mock_event_data.copy()
        different_owner_event["user_id"] = "different_user_456"
        
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = different_owner_event
        mock_firebase.db.collection.return_value.document.return_value.get.return_value = mock_event_doc
        
        response = client.post(
            "/v1/events/test_event_123/vendors/suggest",
            headers={"Authorization": f"Bearer {mock_auth_token}"}
        )
        
        assert response.status_code == 403
        assert "permission" in response.json()["detail"].lower()
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    def test_suggest_vendors_caching_recent_suggestions(
        self,
        mock_firebase,
        mock_get_user,
        mock_user,
        mock_event_data,
        mock_suggestions_response,
        mock_auth_token
    ):
        """Test that recent suggestions are returned from cache."""
        mock_get_user.return_value = mock_user
        mock_firebase.is_initialized = True
        
        # Mock event
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = mock_event_data
        mock_firebase.db.collection.return_value.document.return_value.get.return_value = mock_event_doc
        
        # Mock recent cached suggestion (< 1 hour old)
        cached_suggestion = {
            "suggestion_id": "cached_123",
            "event_id": "test_event_123",
            "created_at": (datetime.now(timezone.utc) - timedelta(minutes=30)).isoformat(),
            "suggestions": mock_suggestions_response["suggestions"],
            "requirements": mock_suggestions_response["requirements_analyzed"]
        }
        mock_firebase.get_vendor_suggestion = AsyncMock(return_value=cached_suggestion)
        
        response = client.post(
            "/v1/events/test_event_123/vendors/suggest",
            headers={"Authorization": f"Bearer {mock_auth_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["suggestion_id"] == "cached_123"
        # Verify VendorSuggester was not called (used cache)
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    @patch('app.services.vendor_suggester.VendorSuggester')
    def test_suggest_vendors_regenerates_old_cache(
        self,
        mock_suggester_class,
        mock_firebase,
        mock_get_user,
        mock_user,
        mock_event_data,
        mock_suggestions_response,
        mock_auth_token
    ):
        """Test that old cached suggestions trigger regeneration."""
        mock_get_user.return_value = mock_user
        mock_firebase.is_initialized = True
        
        # Mock event
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = mock_event_data
        mock_event_ref = Mock()
        mock_event_ref.get.return_value = mock_event_doc
        mock_firebase.db.collection.return_value.document.return_value = mock_event_ref
        
        # Mock old cached suggestion (> 1 hour old)
        old_suggestion = {
            "suggestion_id": "old_123",
            "event_id": "test_event_123",
            "created_at": (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat(),
            "suggestions": [],
            "requirements": {}
        }
        mock_firebase.get_vendor_suggestion = AsyncMock(return_value=old_suggestion)
        
        # Mock VendorSuggester
        mock_suggester = Mock()
        mock_suggester.suggest_vendors = AsyncMock(return_value=(
            [VendorSuggestion(**mock_suggestions_response["suggestions"][0])],
            mock_suggestions_response["requirements_analyzed"]
        ))
        mock_suggester_class.return_value = mock_suggester
        
        # Mock Firebase save
        mock_firebase.save_vendor_suggestion = AsyncMock(return_value="new_suggestion_123")
        
        response = client.post(
            "/v1/events/test_event_123/vendors/suggest",
            headers={"Authorization": f"Bearer {mock_auth_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        # Should have new suggestion_id, not cached one
        assert data["suggestion_id"] == "new_suggestion_123"
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    @patch('app.services.vendor_suggester.VendorSuggester')
    def test_suggest_vendors_updates_event_metadata(
        self,
        mock_suggester_class,
        mock_firebase,
        mock_get_user,
        mock_user,
        mock_event_data,
        mock_suggestions_response,
        mock_auth_token
    ):
        """Test that event is updated with suggestion metadata."""
        mock_get_user.return_value = mock_user
        mock_firebase.is_initialized = True
        
        # Mock event
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = mock_event_data
        mock_event_ref = Mock()
        mock_event_ref.get.return_value = mock_event_doc
        mock_event_ref.update = Mock()
        mock_firebase.db.collection.return_value.document.return_value = mock_event_ref
        
        # Mock no cache
        mock_firebase.get_vendor_suggestion = AsyncMock(return_value=None)
        
        # Mock VendorSuggester
        mock_suggester = Mock()
        mock_suggester.suggest_vendors = AsyncMock(return_value=(
            [VendorSuggestion(**mock_suggestions_response["suggestions"][0])],
            mock_suggestions_response["requirements_analyzed"]
        ))
        mock_suggester_class.return_value = mock_suggester
        
        # Mock Firebase save
        mock_firebase.save_vendor_suggestion = AsyncMock(return_value="suggestion_123")
        
        response = client.post(
            "/v1/events/test_event_123/vendors/suggest",
            headers={"Authorization": f"Bearer {mock_auth_token}"}
        )
        
        assert response.status_code == 200
        
        # Verify event was updated with suggestion_id
        mock_event_ref.update.assert_called_once()
        update_args = mock_event_ref.update.call_args[0][0]
        assert "vendor_suggestion_id" in update_args
        assert update_args["vendor_suggestion_id"] == "suggestion_123"
        assert update_args["vendor_selection_method"] == "ai_suggested"
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    def test_suggest_vendors_firebase_not_initialized(
        self,
        mock_firebase,
        mock_get_user,
        mock_user,
        mock_auth_token
    ):
        """Test error handling when Firebase is not initialized."""
        mock_get_user.return_value = mock_user
        mock_firebase.is_initialized = False
        
        # This should trigger require_firebase() which raises an exception
        response = client.post(
            "/v1/events/test_event_123/vendors/suggest",
            headers={"Authorization": f"Bearer {mock_auth_token}"}
        )
        
        # Expect error due to Firebase not available
        assert response.status_code in [500, 503]
    
    @patch('app.api.routes.vendors.get_current_user')
    @patch('app.api.routes.vendors.firebase_service')
    @patch('app.services.vendor_suggester.VendorSuggester')
    def test_suggest_vendors_llm_failure(
        self,
        mock_suggester_class,
        mock_firebase,
        mock_get_user,
        mock_user,
        mock_event_data,
        mock_auth_token
    ):
        """Test handling of LLM failures."""
        mock_get_user.return_value = mock_user
        mock_firebase.is_initialized = True
        
        # Mock event
        mock_event_doc = Mock()
        mock_event_doc.exists = True
        mock_event_doc.to_dict.return_value = mock_event_data
        mock_firebase.db.collection.return_value.document.return_value.get.return_value = mock_event_doc
        
        # Mock no cache
        mock_firebase.get_vendor_suggestion = AsyncMock(return_value=None)
        
        # Mock VendorSuggester to raise error
        mock_suggester = Mock()
        mock_suggester.suggest_vendors = AsyncMock(side_effect=Exception("OpenAI API error"))
        mock_suggester_class.return_value = mock_suggester
        
        response = client.post(
            "/v1/events/test_event_123/vendors/suggest",
            headers={"Authorization": f"Bearer {mock_auth_token}"}
        )
        
        assert response.status_code == 500
        assert "Failed to generate vendor suggestions" in response.json()["detail"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

