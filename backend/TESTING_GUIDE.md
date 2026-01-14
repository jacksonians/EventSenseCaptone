# Testing the Events Extract API

This guide shows you how to test the `/v1/events/extract` endpoint using various methods.

## Prerequisites

1. **Install Dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set Up Environment**:
   ```bash
   cp env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Start the Server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## Method 1: Using the Test Script (Recommended)

Run the provided test script:

```bash
python test_endpoint.py
```

This will test multiple scenarios and show you the results.

## Method 2: Using curl

### Basic Test
```bash
curl -X POST "http://localhost:8000/v1/events/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "I want to plan a corporate networking event for 150 people in downtown Atlanta on March 15th, 2024 from 6-8 PM at the Georgia Tech Hotel and Conference Center.",
    "time_now": "2024-01-15T10:00:00Z"
  }'
```

### Pretty Print JSON Response
```bash
curl -X POST "http://localhost:8000/v1/events/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Team meeting tomorrow at 2 PM in the conference room",
    "time_now": "2024-01-15T10:00:00Z"
  }' | python -m json.tool
```

## Method 3: Using Python requests

```python
import requests
import json
from datetime import datetime

url = "http://localhost:8000/v1/events/extract"
data = {
    "text": "Birthday party for Sarah on Saturday all day at Central Park",
    "time_now": datetime.now().isoformat()
}

response = requests.post(url, json=data)
print(json.dumps(response.json(), indent=2))
```

## Method 4: Using FastAPI Interactive Docs

1. Start the server: `uvicorn app.main:app --reload`
2. Open your browser to: `http://localhost:8000/docs`
3. Find the `/v1/events/extract` endpoint
4. Click "Try it out"
5. Enter your test data in the request body
6. Click "Execute"

## Method 5: Using Postman or Insomnia

1. Create a new POST request
2. URL: `http://localhost:8000/v1/events/extract`
3. Headers: `Content-Type: application/json`
4. Body (raw JSON):
```json
{
  "text": "Your event description here",
  "time_now": "2024-01-15T10:00:00Z"
}
```

## Test Cases to Try

### 1. Corporate Event
```json
{
  "text": "I want to plan a corporate networking event for 150 people in downtown Atlanta on March 15th, 2024 from 6-8 PM at the Georgia Tech Hotel and Conference Center. It should be a cocktail reception with light appetizers.",
  "time_now": "2024-01-15T10:00:00Z"
}
```

### 2. Simple Meeting
```json
{
  "text": "Team meeting tomorrow at 2 PM in the conference room",
  "time_now": "2024-01-15T10:00:00Z"
}
```

### 3. All-Day Event
```json
{
  "text": "Birthday party for Sarah on Saturday all day at Central Park",
  "time_now": "2024-01-15T10:00:00Z"
}
```

### 4. Wedding Event
```json
{
  "text": "Wedding reception for 200 guests on June 20th, 2024 at 5 PM at the Grand Ballroom in New York City",
  "time_now": "2024-01-15T10:00:00Z"
}
```

### 5. Minimal Information
```json
{
  "text": "Coffee meeting next week",
  "time_now": "2024-01-15T10:00:00Z"
}
```

## Expected Response Format

```json
{
  "event_id": "uuid-string",
  "user_id": "placeholder_user_id",
  "event_creation_time": "2024-01-15T10:00:00Z",
  "name": "Event Name",
  "description": "Event Description",
  "start_time": {
    "value": "2024-03-15T18:00:00-05:00",
    "timezone": "America/New_York"
  },
  "all_day": false,
  "duration_minutes": 120,
  "location": {
    "raw": "Georgia Tech Hotel and Conference Center, downtown Atlanta",
    "normalized": {
      "venue": "Georgia Tech Hotel and Conference Center",
      "locality": "Atlanta",
      "region": "Georgia",
      "country": "United States"
    }
  },
  "attendees": 150
}
```

## Troubleshooting

### Server Won't Start
- Check if port 8000 is available
- Make sure you're in the backend directory
- Verify all dependencies are installed

### API Returns Errors
- Check if your OpenAI API key is set correctly
- Verify the request format matches the schema
- Check server logs for detailed error messages

### Connection Refused
- Make sure the server is running on the correct port
- Check if there are any firewall issues
- Verify the URL is correct

## Health Check

Test if the server is running:
```bash
curl http://localhost:8000/health
```

Should return:
```json
{"status": "healthy"}
```
