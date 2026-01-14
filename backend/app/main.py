from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import events, users, checklists, schedule, vendors
from app.core.config import settings
from app.services.firebase_service import firebase_service
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="EventAI API",
    description="AI-powered event extraction API using OpenAI structured output with Firebase authentication",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(events.router, prefix="/v1")
app.include_router(users.router, prefix="/v1")
app.include_router(checklists.router, prefix="/v1")
app.include_router(schedule.router, prefix="/v1")
app.include_router(vendors.router, prefix="/v1")

@app.get("/")
async def root():
    return {
        "message": "EventSense API is running",
        "firebase_initialized": firebase_service.is_initialized,
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "firebase_initialized": firebase_service.is_initialized,
        "environment": settings.ENV
    }

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting EventAI API server...")
    
    if firebase_service.is_initialized:
        logger.info("✅ Firebase service initialized successfully")
    else:
        logger.warning("⚠️ Firebase service not initialized - authentication features disabled")
    
    logger.info(f"Environment: {settings.ENV}")
    logger.info(f"Debug mode: {settings.DEBUG}")

