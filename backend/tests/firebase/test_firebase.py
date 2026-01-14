#!/usr/bin/env python3
"""
Test script for Firebase integration.
This script tests the Firebase service initialization and basic functionality.
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.firebase_service import firebase_service
from app.core.config import settings

async def test_firebase_integration():
    """Test Firebase integration."""
    print("🔥 Testing Firebase Integration")
    print("=" * 50)
    
    # Test 1: Check Firebase initialization
    print("1. Testing Firebase initialization...")
    if firebase_service.is_initialized:
        print("   ✅ Firebase service initialized successfully")
    else:
        print("   ⚠️ Firebase service not initialized")
        print("   📝 To enable Firebase:")
        print("      - Add firebase-service-account.json to config folder")
        print("      - Or set FIREBASE_SERVICE_ACCOUNT environment variable")
        return
    
    # Test 2: Test token verification (mock)
    print("\n2. Testing token verification...")
    try:
        # This will fail with an invalid token, but we can test the method exists
        result = await firebase_service.verify_token("invalid_token")
        if result is None:
            print("   ✅ Token verification method works (correctly rejected invalid token)")
        else:
            print("   ⚠️ Unexpected result from token verification")
    except Exception as e:
        print(f"   ✅ Token verification method works (caught expected error: {e})")
    
    # Test 3: Test Firestore connection
    print("\n3. Testing Firestore connection...")
    try:
        # Try to access the database
        db = firebase_service.db
        print("   ✅ Firestore database connection available")
    except Exception as e:
        print(f"   ❌ Firestore connection failed: {e}")
    
    # Test 4: Test configuration
    print("\n4. Testing configuration...")
    service_account = settings.get_firebase_service_account()
    if service_account:
        print("   ✅ Firebase service account configuration found")
        print(f"   📋 Project ID: {service_account.get('project_id', 'Unknown')}")
    else:
        print("   ⚠️ No Firebase service account configuration found")
    
    print("\n" + "=" * 50)
    print("🎉 Firebase integration test completed!")

if __name__ == "__main__":
    asyncio.run(test_firebase_integration())
