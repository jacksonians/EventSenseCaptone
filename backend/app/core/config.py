from pydantic_settings import BaseSettings
from typing import Optional
import os
import json

class Settings(BaseSettings):
    # Environment
    ENV: str = "development"
    DEBUG: bool = True
    NODE_ENV: str = "development"
    
    # OpenAI Configuration
    OPENAI_API_KEY: Optional[str] = None
    
    # Database Configuration
    DB_HOST: str = "localhost"
    DB_PORT: str = "5432"
    DB_NAME: str = "eventai_db"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"
    
    # Server Configuration
    PORT: str = "5001"
    
    # JWT Configuration
    JWT_SECRET: str = "your-secret-key-change-this-in-production"
    JWT_EXPIRE: str = "7d"
    
    # Frontend URL (for CORS)
    FRONTEND_URL: str = "http://localhost:3000"
    
    # Email Configuration
    EMAIL_SERVICE: str = "gmail"
    EMAIL_USER: str = "your-email@gmail.com"
    EMAIL_PASSWORD: str = "your-app-specific-password"
    
    # Firebase Configuration
    FIREBASE_SERVICE_ACCOUNT_PATH: Optional[str] = "config/firebase-service-account.json"
    FIREBASE_SERVICE_ACCOUNT: Optional[str] = None
    
    class Config:
        env_file = ".env"
    
    def get_firebase_service_account(self) -> Optional[dict]:
        """Get Firebase service account configuration."""
        # Try environment variable first (for production)
        if self.FIREBASE_SERVICE_ACCOUNT:
            try:
                return json.loads(self.FIREBASE_SERVICE_ACCOUNT)
            except json.JSONDecodeError:
                print("Warning: Invalid FIREBASE_SERVICE_ACCOUNT JSON format")
                return None
        
        # Try file path (for development)
        if self.FIREBASE_SERVICE_ACCOUNT_PATH and os.path.exists(self.FIREBASE_SERVICE_ACCOUNT_PATH):
            try:
                with open(self.FIREBASE_SERVICE_ACCOUNT_PATH, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not read Firebase service account file: {e}")
                return None
        
        return None

settings = Settings()

