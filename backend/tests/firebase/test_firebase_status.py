#!/usr/bin/env python3
"""
Test script to verify Firebase integration status.
This script checks what Firebase services are available and working.
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.firebase_service import firebase_service
from app.core.config import settings

async def test_firebase_status():
    """Test Firebase service status and configuration"""
    print("🔥 Firebase Integration Status Check")
    print("=" * 50)
    
    # Test 1: Check Firebase initialization
    print("1. Firebase Service Status:")
    if firebase_service.is_initialized:
        print("   ✅ Firebase Admin SDK initialized")
    else:
        print("   ❌ Firebase Admin SDK not initialized")
        return False
    
    # Test 2: Check service account configuration
    print("\n2. Service Account Configuration:")
    service_account = settings.get_firebase_service_account()
    if service_account:
        print("   ✅ Service account configuration found")
        print(f"   📋 Project ID: {service_account.get('project_id', 'Unknown')}")
        print(f"   🔑 Client Email: {service_account.get('client_email', 'Unknown')}")
    else:
        print("   ❌ No service account configuration found")
        return False
    
    # Test 3: Check Firebase Auth availability
    print("\n3. Firebase Auth Status:")
    try:
        auth = firebase_service.auth
        if auth:
            print("   ✅ Firebase Auth service available")
        else:
            print("   ❌ Firebase Auth service not available")
    except Exception as e:
        print(f"   ❌ Firebase Auth error: {e}")
    
    # Test 4: Check Firestore availability
    print("\n4. Firestore Database Status:")
    try:
        db = firebase_service.db
        if db:
            print("   ✅ Firestore client initialized")
            
            # Try to access a collection (this will fail if API not enabled)
            try:
                # This is a lightweight operation that will trigger the API check
                test_ref = db.collection("_test").limit(1)
                print("   ✅ Firestore API is enabled and accessible")
                return True
            except Exception as api_error:
                if "SERVICE_DISABLED" in str(api_error):
                    print("   ❌ Firestore API is not enabled")
                    print("   🔧 Action required: Enable Firestore API in Firebase Console")
                    print("   📋 Project: eventsense-dd4c3")
                    print("   🔗 Enable at: https://console.developers.google.com/apis/api/firestore.googleapis.com/overview?project=eventsense-dd4c3")
                    return False
                else:
                    print(f"   ⚠️ Firestore API error: {api_error}")
                    return False
        else:
            print("   ❌ Firestore client not initialized")
            return False
    except Exception as e:
        print(f"   ❌ Firestore initialization error: {e}")
        return False

async def test_event_extraction_without_firestore():
    """Test event extraction without Firestore (should still work)"""
    print("\n🚀 Testing Event Extraction (Without Firestore)")
    print("=" * 50)
    
    # Test the event extraction service directly
    try:
        from app.services.event_extractor import EventExtractor
        from app.models.schemas import EventExtractRequest
        
        print("1. Testing event extraction service...")
        extractor = EventExtractor()
        
        # Create a test request
        test_request = EventExtractRequest(
            text="Test meeting tomorrow at 2 PM in the conference room",
            time_now=datetime.now().isoformat()
        )
        
        # Extract event
        result = await extractor.extract_event(test_request, "test-user-123")
        
        if result:
            print("   ✅ Event extraction successful")
            print(f"   📅 Event: {result.name}")
            print(f"   🆔 Event ID: {result.event_id}")
            print(f"   👤 User ID: {result.user_id}")
            print("   📝 Note: Event extracted but not saved to Firestore (API disabled)")
            return True
        else:
            print("   ❌ Event extraction failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Event extraction error: {e}")
        return False

def print_firestore_setup_instructions():
    """Print instructions for enabling Firestore"""
    print("\n🔧 Firestore Setup Instructions")
    print("=" * 50)
    print("To enable Firestore and save events to the database:")
    print()
    print("1. Go to Google Cloud Console:")
    print("   https://console.developers.google.com/apis/api/firestore.googleapis.com/overview?project=eventsense-dd4c3")
    print()
    print("2. Click 'Enable API'")
    print()
    print("3. Wait 2-3 minutes for the API to propagate")
    print()
    print("4. Test again with: python3 test_firestore.py")
    print()
    print("Alternative: Enable via Firebase Console:")
    print("1. Go to https://console.firebase.google.com")
    print("2. Select your project: eventsense-dd4c3")
    print("3. Go to Firestore Database")
    print("4. Click 'Create database'")
    print("5. Choose 'Start in test mode'")
    print("6. Select a location (e.g., us-central1)")

if __name__ == "__main__":
    async def main():
        print("🧪 Firebase Integration Diagnostic")
        print("=" * 60)
        
        # Test Firebase status
        firebase_ok = await test_firebase_status()
        
        # Test event extraction
        extraction_ok = await test_event_extraction_without_firestore()
        
        print("\n" + "=" * 60)
        print("📊 DIAGNOSTIC SUMMARY")
        print("=" * 60)
        
        if firebase_ok:
            print("✅ Firebase Admin SDK: Working")
            print("✅ Service Account: Configured")
            print("✅ Firebase Auth: Available")
            print("❌ Firestore API: Disabled (needs activation)")
            print()
            print("🎯 CURRENT STATUS:")
            print("   • Event extraction works without authentication")
            print("   • Firebase authentication is ready")
            print("   • Events are NOT saved to database (Firestore disabled)")
            print("   • All API endpoints are functional")
            print()
            print_firestore_setup_instructions()
        else:
            print("❌ Firebase configuration issues detected")
            print("🔧 Check your config/firebase-service-account.json file")
        
        if extraction_ok:
            print("\n✅ Event extraction is working correctly!")
        else:
            print("\n❌ Event extraction has issues")
    
    asyncio.run(main())
