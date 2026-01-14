# EventAI Backend - Event Extraction API

A FastAPI backend that uses OpenAI's structured output to extract event information from natural language text, with Firebase authentication and data persistence.

## Features

- **AI-Powered Extraction**: Uses OpenAI's GPT-4o with structured output
- **Structured Response**: Guaranteed JSON schema compliance using Pydantic models
- **Firebase Authentication**: Secure user authentication with Firebase Auth
- **Data Persistence**: Event storage in Firestore database
- **User Management**: Profile management and user-specific event storage
- **RESTful API**: Simple HTTP endpoints for easy integration

## Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Environment Variables**:
   ```bash
   cp env.example .env
   # Edit .env and add your OpenAI API key and Firebase configuration
   ```

3. **Configure Firebase**:
   - Download your Firebase service account JSON file from Firebase Console
   - Rename it to `firebase-service-account.json` and place it in the backend folder
   - Or set the `FIREBASE_SERVICE_ACCOUNT` environment variable with the JSON content

4. **Start the Server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Test the API**:
   ```bash
   python test_endpoint.py
   ```

## API Endpoints

### Event Management

#### POST `/v1/events/extract`

Extract structured event information from natural language text.

**Authentication**: Optional (events are saved to Firebase if authenticated)

**Request Body**:
```json
{
  "text": "I want to plan a corporate networking event for 150 people in downtown Atlanta on March 15th, 2024 from 6-8 PM at the Georgia Tech Hotel and Conference Center.",
  "time_now": "2024-01-15T10:00:00Z"
}
```

**Response**:
```json
{
  "event_id": "uuid-string",
  "user_id": "firebase_user_id",
  "event_creation_time": "2024-01-15T10:00:00Z",
  "name": "Corporate Networking Event",
  "description": "A corporate networking event for 150 people...",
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

#### GET `/v1/events`

Get all events for the authenticated user.

**Authentication**: Required

**Response**: Array of event objects

#### GET `/v1/events/{event_id}`

Get a specific event by ID.

**Authentication**: Required

**Response**: Event object

#### DELETE `/v1/events/{event_id}`

Delete a specific event by ID.

**Authentication**: Required

**Response**: Success message

### User Management

#### GET `/v1/user/profile`

Get the current user's profile information.

**Authentication**: Required

#### PUT `/v1/user/profile`

Update the current user's profile information.

**Authentication**: Required

#### POST `/v1/user/initialize`

Initialize user profile in Firestore.

**Authentication**: Required

#### GET `/v1/user/stats`

Get user statistics (event count, etc.).

**Authentication**: Required

## Testing

- **Interactive Docs**: Visit `http://localhost:8000/docs`
- **Test Script**: Run `python test_endpoint.py`
- **Quick Test**: Run `./quick_test.sh`
- **Manual Testing**: See `TESTING_GUIDE.md`

## Architecture

```
app/
├── api/routes/
│   ├── events.py           # Event management endpoints
│   └── users.py            # User management endpoints
├── core/config.py          # Configuration settings
├── domain/prompts.py       # AI prompts
├── middleware/auth.py       # Firebase authentication middleware
├── models/
│   ├── schemas.py          # API request/response models
│   └── openai_schemas.py   # OpenAI structured output models
├── services/
│   ├── event_extractor.py  # AI extraction service
│   └── firebase_service.py # Firebase authentication and database service
└── main.py                 # FastAPI application
```

## Dependencies

- **FastAPI**: Web framework
- **OpenAI**: AI language model integration
- **Firebase Admin SDK**: Firebase authentication and Firestore database
- **Pydantic**: Data validation and serialization
- **Uvicorn**: ASGI server

## Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `FIREBASE_SERVICE_ACCOUNT_PATH`: Path to Firebase service account JSON file (optional)
- `FIREBASE_SERVICE_ACCOUNT`: Firebase service account JSON as environment variable (optional)
- `ENV`: Environment (default: development)
- `DEBUG`: Debug mode (default: true)

## Firebase Setup

1. **Get Firebase Service Account**:
   - Go to [Firebase Console](https://console.firebase.google.com)
   - Select your project
   - Go to Project Settings → Service Accounts
   - Generate a new private key
   - Download the JSON file

2. **Configure Firebase**:
   - **Development**: Place the JSON file as `firebase-service-account.json` in the backend folder
   - **Production**: Set the `FIREBASE_SERVICE_ACCOUNT` environment variable with the JSON content

3. **Firestore Collections**:
   - `users`: User profile data
   - `events`: User events extracted from text

## Notes

- Firebase authentication is optional for event extraction
- Events are automatically saved to Firestore when users are authenticated
- Structured output ensures 100% schema compliance
- User profiles are managed through Firebase Auth and Firestore