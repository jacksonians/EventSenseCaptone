# Events Extract API Documentation

## Overview

The `/v1/events/extract` endpoint uses OpenAI's structured output feature with Pydantic models to extract event information from natural language text. This ensures exact structured output that always matches the expected schema.

**Note**: This API currently operates without database storage - it only extracts and returns structured event data.

## Endpoint

```
POST /v1/events/extract
```

## Request Body

```json
{
  "text": "string - Natural language description of the event",
  "time_now": "string - ISO format datetime string (current time reference)"
}
```

## Response

```json
{
  "event_id": "string - Unique event identifier",
  "user_id": "string - User who created the event",
  "event_creation_time": "string - ISO format datetime when event was created",
  "name": "string - Event name/title",
  "description": "string - Event description",
  "start_time": {
    "value": "string - ISO format datetime of event start",
    "timezone": "string - Timezone (e.g., 'UTC', 'America/New_York')"
  },
  "all_day": "boolean - Whether event is all-day",
  "duration_minutes": "integer - Event duration in minutes",
  "location": {
    "raw": "string - Original location text",
    "normalized": {
      "venue": "string - Venue name",
      "street": "string - Street address",
      "locality": "string - City/town",
      "region": "string - State/province",
      "country": "string - Country",
      "latitude": "number - Latitude coordinate",
      "longitude": "number - Longitude coordinate"
    }
  },
  "attendees": "integer - Expected number of attendees"
}
```

## Example Request

```bash
curl -X POST "http://localhost:8000/v1/events/extract" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "I want to plan a corporate networking event for 150 people in downtown Atlanta on March 15th, 2024 from 6-8 PM at the Georgia Tech Hotel and Conference Center.",
    "time_now": "2024-01-15T10:00:00Z"
  }'
```

## Example Response

```json
{
  "event_id": "123e4567-e89b-12d3-a456-426614174000",
  "user_id": "placeholder_user_id",
  "event_creation_time": "2024-01-15T10:00:00Z",
  "name": "Corporate Networking Event",
  "description": "A corporate networking event for 150 people featuring cocktail reception with light appetizers",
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

## Structured Output Feature

This API uses OpenAI's structured output feature with `response_format`, which ensures:

- **Exact Schema Compliance**: The response always matches the expected Pydantic model structure
- **No JSON Parsing Errors**: The output is guaranteed to be valid JSON
- **Type Safety**: All fields are properly typed and validated
- **Consistent Format**: Every response follows the exact same structure

The structured output is implemented using:
- Pydantic models for schema definition (`EventExtractOpenAI`)
- OpenAI's `beta.chat.completions.parse` method with `response_format`
- Native SDK support for automatic deserialization
- Automatic validation and type conversion

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Environment Variables**:
   Create a `.env` file in the backend directory:
   ```bash
   cp env.example .env
   ```
   
   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_actual_openai_api_key_here
   ```

3. **Start the Server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

4. **Test the API**:
   ```bash
   python test_corrected_api.py
   ```

## Error Handling

The API includes comprehensive error handling:

- **500 Internal Server Error**: If OpenAI API fails or extraction fails
- **422 Validation Error**: If request body doesn't match expected schema
- **Connection Error**: If OpenAI API is unreachable

In case of errors, the API will return a fallback response with error details in the description field.

## Notes

- The API uses OpenAI's structured output feature with Pydantic models for exact schema compliance
- Uses GPT-4o-2024-08-06 model for optimal structured output performance
- All times are converted to ISO format with timezone information
- Missing information is filled with reasonable defaults
- The API is designed to be robust and handle various input formats
- Structured output ensures 100% compliance with the response schema
