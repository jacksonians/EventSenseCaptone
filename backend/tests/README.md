# EventAI Backend Test Suite

This directory contains comprehensive tests for the EventAI backend application. Tests are organized by category and functionality.

## Directory Structure

```
tests/
├── __init__.py              # Package initialization
├── conftest.py              # Pytest configuration and shared fixtures
├── run_tests.py             # Main test runner script
├── README.md                # This file
├── unit/                    # Unit tests for individual components
│   └── quick_server_test.py
├── integration/             # Integration tests for complete workflows
│   ├── test_comprehensive.py
│   ├── test_event_saving.py
│   └── test_final.py
├── firebase/                # Firebase-specific tests
│   ├── test_firebase.py
│   ├── test_firebase_status.py
│   └── test_firestore.py
├── api/                     # API endpoint tests
│   ├── test_auth_endpoints.py
│   └── test_endpoint.py
└── data/                    # Test data files (if needed)
```

## Running Tests

### Run All Tests
```bash
# From the backend directory
python tests/run_tests.py
```

### Run Specific Test Categories
```bash
# Unit tests only
python tests/unit/quick_server_test.py

# Firebase tests only
python tests/firebase/test_firebase.py

# API tests only
python tests/api/test_endpoint.py

# Integration tests only
python tests/integration/test_comprehensive.py
```

### Run with Pytest (if installed)
```bash
# Install pytest
pip install pytest

# Run all tests
pytest tests/

# Run specific category
pytest tests/unit/
pytest tests/firebase/
pytest tests/api/
pytest tests/integration/
```

## Test Categories

### Unit Tests (`unit/`)
- Test individual components in isolation
- Fast execution
- No external dependencies
- Examples: service functions, utility functions

### Integration Tests (`integration/`)
- Test complete workflows
- May involve multiple components
- Test real data flow
- Examples: end-to-end event extraction, user workflows

### Firebase Tests (`firebase/`)
- Test Firebase integration
- Test Firestore operations
- Test authentication
- May require Firebase configuration

### API Tests (`api/`)
- Test HTTP endpoints
- Test request/response handling
- Test authentication middleware
- Test error handling

## Test Configuration

### Environment Variables
Tests use the following environment variables:
- `FIREBASE_SERVICE_ACCOUNT`: Path to Firebase service account JSON
- `TEST_MODE`: Set to `true` for test mode
- `API_BASE_URL`: Base URL for API testing (default: http://localhost:8000)

### Test Data
- Sample event data is provided in `conftest.py`
- Test users and authentication tokens are mocked
- Test data is cleaned up after each test

## Writing New Tests

### Test File Naming
- Unit tests: `test_*.py`
- Integration tests: `test_*.py`
- Firebase tests: `test_firebase_*.py`
- API tests: `test_*_endpoints.py`

### Test Function Naming
- Use descriptive names: `test_event_extraction_with_valid_data`
- Use underscores to separate words
- Start with `test_`

### Example Test Structure
```python
import pytest
from app.services.event_extractor import EventExtractor

def test_event_extraction_success(sample_event_data):
    """Test successful event extraction."""
    # Arrange
    extractor = EventExtractor()
    
    # Act
    result = extractor.extract_event(sample_event_data)
    
    # Assert
    assert result is not None
    assert result.name == "Expected Event Name"
```

## Test Dependencies

### Required Packages
- `pytest` (optional, for advanced testing features)
- `requests` (for API testing)
- `asyncio` (for async tests)

### Firebase Dependencies
- `firebase-admin` (for Firebase tests)
- Valid Firebase service account JSON file

## Troubleshooting

### Common Issues

1. **Firebase Tests Failing**
   - Ensure Firebase service account is configured
   - Check if Firestore API is enabled
   - Verify Firebase project permissions

2. **API Tests Failing**
   - Ensure the server is running on localhost:8000
   - Check if all required services are started
   - Verify API endpoints are accessible

3. **Import Errors**
   - Ensure you're running tests from the backend directory
   - Check Python path configuration
   - Verify all dependencies are installed

### Debug Mode
Run tests with verbose output:
```bash
python tests/run_tests.py --verbose
```

## Continuous Integration

Tests are designed to run in CI/CD pipelines:
- No interactive prompts
- Clear exit codes (0 for success, 1 for failure)
- Comprehensive error reporting
- Automatic cleanup of test data

## Contributing

When adding new tests:
1. Follow the existing naming conventions
2. Add appropriate docstrings
3. Use the provided fixtures when possible
4. Clean up test data after tests
5. Update this README if adding new test categories
