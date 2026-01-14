# Configuration Files

This directory contains all configuration files for the EventAI backend.

## Files

- `firebase.js` - Firebase configuration for Node.js services
- `firebase-service-account.json` - Firebase service account credentials
- `.env.example` - Environment variables template
- `.gitignore` - Git ignore rules

## Environment Variables

Copy `.env.example` to `.env` and configure the following variables:

```bash
# Database
DATABASE_URL=your_database_url_here

# Firebase
FIREBASE_SERVICE_ACCOUNT=path/to/firebase-service-account.json
FIREBASE_PROJECT_ID=your-project-id

# API
API_HOST=0.0.0.0
API_PORT=8000
API_VERSION=v1

# Security
SECRET_KEY=your_secret_key_here
JWT_SECRET=your_jwt_secret_here

# External Services
OPENAI_API_KEY=your_openai_api_key_here

# Environment
ENVIRONMENT=development
DEBUG=true
```

## Security Notes

- Never commit `.env` files to version control
- Keep `firebase-service-account.json` secure
- Use strong, unique values for secret keys
- Rotate credentials regularly in production

## Firebase Setup

1. Download your Firebase service account JSON file
2. Place it in this directory as `firebase-service-account.json`
3. Update the `FIREBASE_PROJECT_ID` in your `.env` file
4. Ensure Firestore API is enabled in your Firebase project
