# EventAI Backend

A comprehensive backend service for the EventAI application, providing event extraction, user management, and Firebase integration.

## 🏗️ Architecture

The backend is built with a clean, modular architecture:

```
backend/
├── app/                     # Main application code
│   ├── api/                # API routes and endpoints
│   ├── core/               # Core configuration and settings
│   ├── db/                 # Database session management
│   ├── domain/             # Domain-specific logic
│   ├── middleware/         # Custom middleware
│   ├── models/             # Data models and schemas
│   └── services/           # Business logic services
├── config/                 # Configuration files
├── controllers/            # Node.js controllers (legacy)
├── middleware/             # Node.js middleware (legacy)
├── models/                 # Node.js models (legacy)
├── routes/                 # Node.js routes (legacy)
├── services/               # Node.js services (legacy)
├── scripts/                # Utility scripts
├── tests/                  # Comprehensive test suite
├── docs/                   # Documentation
├── requirements.txt        # Python dependencies
├── package.json           # Node.js dependencies
└── server.js              # Node.js server (legacy)
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Firebase project with Firestore enabled

### Installation

1. **Clone and navigate to backend:**
   ```bash
   cd backend
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

4. **Configure environment:**
   ```bash
   cp config/.env.example .env
   # Edit .env with your configuration
   ```

5. **Set up Firebase:**
   - Place your Firebase service account JSON in `config/firebase-service-account.json`
   - Update `FIREBASE_PROJECT_ID` in your `.env` file

### Running the Application

#### Python FastAPI Server (Primary)
```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### Node.js Server (Legacy)
```bash
# Development mode
npm run dev

# Production mode
npm start
```

## 🧪 Testing

### Run All Tests
```bash
python tests/run_tests.py
```

### Run Specific Test Categories
```bash
# Unit tests
python tests/unit/quick_server_test.py

# Firebase tests
python tests/firebase/test_firebase.py

# API tests
python tests/api/test_endpoint.py

# Integration tests
python tests/integration/test_comprehensive.py
```

### Test Categories
- **Unit Tests**: Individual component testing
- **Integration Tests**: End-to-end workflow testing
- **Firebase Tests**: Firebase service testing
- **API Tests**: HTTP endpoint testing

## 📚 API Documentation

### Core Endpoints

#### Event Extraction
- `POST /v1/events/extract` - Extract event information from text
- `GET /v1/events` - Get user events (requires auth)
- `GET /v1/events/{event_id}` - Get specific event (requires auth)

#### User Management
- `GET /v1/user/profile` - Get user profile (requires auth)
- `PUT /v1/user/profile` - Update user profile (requires auth)
- `GET /v1/user/stats` - Get user statistics (requires auth)

#### System
- `GET /` - Root endpoint with system status
- `GET /health` - Health check endpoint
- `GET /docs` - Interactive API documentation

### Authentication

The API supports Firebase authentication:
- Include `Authorization: Bearer <firebase_token>` header
- Some endpoints work without authentication
- User-specific data requires valid authentication

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | - |
| `FIREBASE_SERVICE_ACCOUNT` | Path to Firebase service account JSON | - |
| `FIREBASE_PROJECT_ID` | Firebase project ID | - |
| `API_HOST` | API server host | `0.0.0.0` |
| `API_PORT` | API server port | `8000` |
| `SECRET_KEY` | Application secret key | - |
| `OPENAI_API_KEY` | OpenAI API key for event extraction | - |
| `ENVIRONMENT` | Environment (development/production) | `development` |

### Firebase Setup

1. **Create Firebase Project:**
   - Go to [Firebase Console](https://console.firebase.google.com)
   - Create a new project
   - Enable Firestore Database

2. **Generate Service Account:**
   - Go to Project Settings > Service Accounts
   - Generate new private key
   - Download JSON file
   - Place in `config/firebase-service-account.json`

3. **Enable APIs:**
   - Enable Firestore API
   - Enable Firebase Authentication API

## 🏗️ Development

### Code Structure

#### Python (FastAPI)
- **Models**: Pydantic schemas for data validation
- **Services**: Business logic and external service integration
- **API Routes**: HTTP endpoint definitions
- **Middleware**: Authentication and request processing

#### Node.js (Legacy)
- **Controllers**: Request handling logic
- **Models**: Data models and database operations
- **Routes**: Express.js route definitions
- **Services**: External service integrations

### Adding New Features

1. **API Endpoints:**
   - Add route in `app/api/routes/`
   - Create corresponding service in `app/services/`
   - Add tests in `tests/api/`

2. **Database Operations:**
   - Update models in `app/models/`
   - Add database operations in `app/services/`
   - Test with Firebase integration tests

3. **External Services:**
   - Create service class in `app/services/`
   - Add configuration in `app/core/config.py`
   - Test with unit tests

## 🐳 Docker

### Build and Run
```bash
# Build image
docker build -t eventai-backend .

# Run container
docker run -p 8000:8000 eventai-backend
```

### Docker Compose
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📊 Monitoring

### Health Checks
- `GET /health` - Basic health check
- `GET /` - System status with Firebase status

### Logging
- Application logs to stdout
- Error tracking and debugging
- Request/response logging

## 🔒 Security

### Authentication
- Firebase JWT token validation
- Secure token verification
- User session management

### Data Protection
- Input validation with Pydantic
- SQL injection prevention
- XSS protection
- CORS configuration

## 🚀 Deployment

### Production Checklist
- [ ] Set `ENVIRONMENT=production`
- [ ] Configure secure `SECRET_KEY`
- [ ] Set up proper Firebase permissions
- [ ] Enable HTTPS
- [ ] Configure monitoring and logging
- [ ] Set up backup procedures

### Environment-Specific Configuration
- Development: Debug mode, detailed logging
- Staging: Production-like with test data
- Production: Optimized performance, security hardening

## 🤝 Contributing

1. Follow the existing code structure
2. Add tests for new features
3. Update documentation
4. Follow Python/Node.js best practices
5. Use meaningful commit messages

## 📝 License

This project is part of the EventAI application. See the main project README for license information.
