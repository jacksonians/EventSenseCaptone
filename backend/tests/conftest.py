"""
Pytest configuration and shared fixtures for EventAI Backend tests.

This file contains common test fixtures and configuration that can be used
across all test modules.
"""

import pytest
import asyncio
import os
import sys
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def test_data_dir():
    """Path to test data directory."""
    return Path(__file__).parent / "data"

@pytest.fixture
def sample_event_data():
    """Sample event data for testing."""
    return {
        "event_id": "test-event-123",
        "user_id": "test-user-456",
        "name": "Test Event",
        "description": "This is a test event for unit testing",
        "start_time": {
            "value": "2024-01-15T14:00:00Z",
            "timezone": "UTC"
        },
        "all_day": False,
        "duration_minutes": 60,
        "location": {
            "raw": "Test Location",
            "normalized": {
                "venue": "Test Venue",
                "locality": "Test City",
                "region": "Test State",
                "country": "Test Country"
            }
        },
        "attendees": 10,
        "created_at": "2024-01-15T10:00:00Z"
    }

@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "uid": "test-user-456",
        "email": "test@example.com",
        "name": "Test User",
        "email_verified": True,
        "preferences": {
            "notifications": True,
            "theme": "light"
        },
        "created_at": "2024-01-15T10:00:00Z"
    }

@pytest.fixture
def mock_firebase_token():
    """Mock Firebase token for testing."""
    return "mock-firebase-token-12345"

@pytest.fixture
def api_base_url():
    """Base URL for API testing."""
    return "http://localhost:8000"

@pytest.fixture
def test_headers():
    """Default headers for API testing."""
    return {
        "Content-Type": "application/json",
        "User-Agent": "EventAI-Test-Suite/1.0"
    }

@pytest.fixture
def authenticated_headers(mock_firebase_token):
    """Headers for authenticated API testing."""
    return {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {mock_firebase_token}",
        "User-Agent": "EventAI-Test-Suite/1.0"
    }
