# Firebase Backend Integration Guide

## Overview

The EventAI backend has been successfully integrated with Firebase for authentication and data persistence. This guide covers the setup and usage of Firebase features.

## What's Been Added

### 🔧 New Files Created
- `app/services/firebase_service.py` - Firebase authentication and Firestore operations
- `app/middleware/auth.py` - Authentication middleware for FastAPI
- `app/api/routes/users.py` - User management endpoints
- `test_firebase.py` - Firebase integration test script
- `.gitignore` - Excludes Firebase service account files

### 📝 Modified Files
- `requirements.txt` - Added Firebase Admin SDK dependency
- `env.example` - Added Firebase configuration options
- `app/core/config.py` - Added Firebase configuration management
- `app/api/routes/events.py` - Integrated Firebase authentication and storage
- `app/main.py` - Added Firebase initialization and user routes
- `README.md` - Updated with Firebase documentation

## Firebase Features

### 🔐 Authentication
- **Firebase Auth Integration**: Verify Firebase ID tokens
- **Optional Authentication**: Event extraction works with or without authentication
- **User Management**: Profile creation and management in Firestore

### 💾 Data Persistence
- **Firestore Integration**: Store user events and profiles
- **User-Specific Data**: Events are tied to authenticated users
- **Automatic Storage**: Events are saved when users are authenticated

### 🛡️ Security
- **Token Verification**: Secure Firebase ID token validation
- **User Isolation**: Users can only access their own data
- **Service Account Security**: Proper handling of Firebase credentials

## Setup Instructions

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Firebase Service Account

#### Option A: Service Account File (Development)
1. Go to [Firebase Console](https://console.firebase.google.com)
2. Select your project: **eventsense-50863**
3. Go to Project Settings → Service Accounts
4. Click "Generate new private key"
5. Download the JSON file
6. Rename it to `firebase-service-account.json`
7. Place it in the `backend/` folder

#### Option B: Environment Variable (Production)
1. Copy the JSON content from the service account file
2. Add to your `.env` file:
```env
FIREBASE_SERVICE_ACCOUNT={"type":"service_account","project_id":"eventsense-50863",...}
```

### 3. Test Firebase Integration
```bash
python test_firebase.py
```

### 4. Start the Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

### Event Management
- `POST /v1/events/extract` - Extract events (optional auth)
- `GET /v1/events` - Get user events (requires auth)
- `GET /v1/events/{event_id}` - Get specific event (requires auth)
- `DELETE /v1/events/{event_id}` - Delete event (requires auth)

### User Management
- `GET /v1/user/profile` - Get user profile (requires auth)
- `PUT /v1/user/profile` - Update user profile (requires auth)
- `POST /v1/user/initialize` - Initialize user profile (requires auth)
- `GET /v1/user/stats` - Get user statistics (requires auth)

## Authentication

### Using Firebase ID Tokens
Include the Firebase ID token in the Authorization header:
```
Authorization: Bearer <firebase_id_token>
```

### Example with curl
```bash
# Extract event (no auth required)
curl -X POST "http://localhost:8000/v1/events/extract" \
  -H "Content-Type: application/json" \
  -d '{"text": "Meeting tomorrow at 2pm", "time_now": "2024-01-15T10:00:00Z"}'

# Get user events (auth required)
curl -X GET "http://localhost:8000/v1/events" \
  -H "Authorization: Bearer <firebase_id_token>"
```

## Firestore Collections

### `users` Collection
Stores user profile data:
```json
{
  "uid": "firebase_user_id",
  "email": "user@example.com",
  "name": "User Name",
  "picture": "https://...",
  "email_verified": true,
  "preferences": {
    "notifications": true,
    "theme": "light"
  }
}
```

### `events` Collection
Stores extracted events:
```json
{
  "event_id": "uuid",
  "user_id": "firebase_user_id",
  "name": "Event Name",
  "description": "Event description",
  "start_time": {...},
  "location": {...},
  "created_at": "2024-01-15T10:00:00Z"
}
```

## Error Handling

### Firebase Not Initialized
If Firebase is not properly configured:
- Authentication endpoints return `503 Service Unavailable`
- Event extraction still works without authentication
- Warning messages are logged

### Invalid Tokens
- Invalid Firebase tokens return `401 Unauthorized`
- Expired tokens are automatically rejected
- Malformed tokens are handled gracefully

## Security Considerations

### Service Account Security
- **Never commit** `firebase-service-account.json` to version control
- Use environment variables in production
- Rotate service account keys regularly

### Token Security
- Firebase ID tokens are verified server-side
- Tokens are not stored or logged
- User data is isolated by Firebase UID

## Troubleshooting

### "Firebase service account not found"
- Check that `firebase-service-account.json` exists in the backend folder
- Verify the file is valid JSON
- Check file permissions

### "Firebase not initialized"
- Verify service account configuration
- Check Firebase project settings
- Ensure proper permissions

### Authentication Errors
- Verify Firebase ID token is valid
- Check token expiration
- Ensure proper Authorization header format

## Development vs Production

### Development
- Use service account JSON file
- Enable debug logging
- Allow CORS from all origins

### Production
- Use environment variables for service account
- Disable debug logging
- Configure specific CORS origins
- Use HTTPS for all requests

## Next Steps

1. **Test the Integration**: Run `python test_firebase.py`
2. **Configure Frontend**: Update frontend to use Firebase Auth
3. **Deploy**: Set up production Firebase configuration
4. **Monitor**: Use Firebase Console to monitor usage

## Support

For issues with Firebase integration:
1. Check the logs for Firebase initialization messages
2. Verify service account configuration
3. Test with `python test_firebase.py`
4. Check Firebase Console for project status
