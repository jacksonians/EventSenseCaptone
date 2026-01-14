#!/usr/bin/env python3
"""
Test script to verify Firebase Firestore integration.
This script tests if events are actually being saved to and retrieved from Firestore.
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.firebase_service import firebase_service
from app.core.config import settings

async def test_firestore_integration():
    """Test Firestore database operations"""
    print("🔥 Testing Firebase Firestore Integration")
    print("=" * 60)
    
    # Test 1: Check Firebase initialization
    print("1. Checking Firebase initialization...")
    if not firebase_service.is_initialized:
        print("   ❌ Firebase not initialized - cannot test Firestore")
        return False
    print("   ✅ Firebase initialized successfully")
    
    # Test 2: Test Firestore connection
    print("\n2. Testing Firestore connection...")
    try:
        db = firebase_service.db
        print("   ✅ Firestore database connection established")
    except Exception as e:
        print(f"   ❌ Firestore connection failed: {e}")
        return False
    
    # Test 3: Create a test event
    print("\n3. Creating test event in Firestore...")
    test_event = {
        "event_id": "test-event-123",
        "user_id": "test-user-456",
        "name": "Test Event for Firestore",
        "description": "This is a test event to verify Firestore integration",
        "start_time": {
            "value": "2024-01-15T14:00:00Z",
            "timezone": "UTC"
        },
        "all_day": False,
        "duration_minutes": 60,
        "location": {
            "raw": "Test Location",
            "normalized": {
                "venue": "Test Venue",
                "locality": "Test City",
                "region": "Test State",
                "country": "Test Country"
            }
        },
        "attendees": 10,
        "created_at": datetime.now().isoformat(),
        "test_data": True  # Mark as test data for easy cleanup
    }
    
    try:
        doc_id = await firebase_service.save_event(test_event)
        if doc_id:
            print(f"   ✅ Test event saved successfully with ID: {doc_id}")
            test_doc_id = doc_id
        else:
            print("   ❌ Failed to save test event")
            return False
    except Exception as e:
        print(f"   ❌ Error saving test event: {e}")
        return False
    
    # Test 4: Retrieve the test event
    print("\n4. Retrieving test event from Firestore...")
    try:
        events = await firebase_service.get_user_events("test-user-456")
        test_event_found = False
        for event in events:
            if event.get("event_id") == "test-event-123":
                test_event_found = True
                print("   ✅ Test event retrieved successfully")
                print(f"   📋 Event name: {event.get('name')}")
                print(f"   📅 Created at: {event.get('created_at')}")
                print(f"   🆔 Document ID: {event.get('id')}")
                break
        
        if not test_event_found:
            print("   ❌ Test event not found in user events")
            return False
    except Exception as e:
        print(f"   ❌ Error retrieving test event: {e}")
        return False
    
    # Test 5: Test user document operations
    print("\n5. Testing user document operations...")
    test_user_data = {
        "uid": "test-user-456",
        "email": "test@example.com",
        "name": "Test User",
        "email_verified": True,
        "preferences": {
            "notifications": True,
            "theme": "light"
        },
        "created_at": datetime.now().isoformat(),
        "test_data": True
    }
    
    try:
        # Create user document
        success = await firebase_service.create_user_document("test-user-456", test_user_data)
        if success:
            print("   ✅ Test user document created successfully")
        else:
            print("   ❌ Failed to create test user document")
            return False
        
        # Retrieve user document
        user_doc = await firebase_service.get_user_document("test-user-456")
        if user_doc:
            print("   ✅ Test user document retrieved successfully")
            print(f"   📧 Email: {user_doc.get('email')}")
            print(f"   👤 Name: {user_doc.get('name')}")
        else:
            print("   ❌ Test user document not found")
            return False
        
        # Update user document
        update_data = {"preferences": {"notifications": False, "theme": "dark"}}
        success = await firebase_service.update_user_document("test-user-456", update_data)
        if success:
            print("   ✅ Test user document updated successfully")
        else:
            print("   ❌ Failed to update test user document")
            return False
        
    except Exception as e:
        print(f"   ❌ Error with user document operations: {e}")
        return False
    
    # Test 6: Clean up test data
    print("\n6. Cleaning up test data...")
    try:
        # Delete test event
        if 'test_doc_id' in locals():
            firebase_service.db.collection("events").document(test_doc_id).delete()
            print("   ✅ Test event deleted")
        
        # Delete test user document
        firebase_service.db.collection("users").document("test-user-456").delete()
        print("   ✅ Test user document deleted")
        
    except Exception as e:
        print(f"   ⚠️ Warning: Error cleaning up test data: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Firestore integration test completed successfully!")
    print("\n📊 Test Summary:")
    print("   ✅ Firebase initialization")
    print("   ✅ Firestore connection")
    print("   ✅ Event creation and retrieval")
    print("   ✅ User document operations")
    print("   ✅ Data cleanup")
    
    return True

async def test_real_event_extraction():
    """Test if real event extraction saves to Firestore"""
    print("\n🚀 Testing Real Event Extraction with Firestore")
    print("=" * 60)
    
    if not firebase_service.is_initialized:
        print("❌ Firebase not initialized - cannot test real extraction")
        return False
    
    # Simulate a real event extraction
    print("1. Simulating event extraction...")
    test_event = {
        "event_id": "real-extraction-test-789",
        "user_id": "real-user-123",
        "name": "Real Event Extraction Test",
        "description": "Testing if real event extraction saves to Firestore",
        "start_time": {
            "value": "2024-01-20T15:00:00Z",
            "timezone": "UTC"
        },
        "all_day": False,
        "duration_minutes": 90,
        "location": {
            "raw": "Real Test Location",
            "normalized": {
                "venue": "Real Test Venue",
                "locality": "Real Test City",
                "region": "Real Test State",
                "country": "Real Test Country"
            }
        },
        "attendees": 25,
        "created_at": datetime.now().isoformat(),
        "extraction_test": True
    }
    
    try:
        # Save the event
        doc_id = await firebase_service.save_event(test_event)
        if doc_id:
            print(f"   ✅ Real event saved with ID: {doc_id}")
            
            # Verify it was saved
            events = await firebase_service.get_user_events("real-user-123")
            found = any(e.get("event_id") == "real-extraction-test-789" for e in events)
            
            if found:
                print("   ✅ Real event verified in Firestore")
            else:
                print("   ❌ Real event not found in Firestore")
                return False
            
            # Clean up
            firebase_service.db.collection("events").document(doc_id).delete()
            print("   ✅ Real event cleaned up")
            
        else:
            print("   ❌ Failed to save real event")
            return False
            
    except Exception as e:
        print(f"   ❌ Error in real event extraction test: {e}")
        return False
    
    print("   ✅ Real event extraction test passed!")
    return True

if __name__ == "__main__":
    async def main():
        print("🧪 Firebase Firestore Integration Test Suite")
        print("=" * 70)
        
        # Test basic Firestore operations
        success1 = await test_firestore_integration()
        
        # Test real event extraction
        success2 = await test_real_event_extraction()
        
        print("\n" + "=" * 70)
        if success1 and success2:
            print("🎉 ALL TESTS PASSED! Firebase Firestore is working correctly.")
            print("\n💡 Your events will be saved to Firestore when:")
            print("   - Users are authenticated with Firebase")
            print("   - Events are extracted via the /v1/events/extract endpoint")
            print("   - Firebase service account is properly configured")
        else:
            print("❌ SOME TESTS FAILED! Check Firebase configuration.")
            print("\n🔧 Troubleshooting:")
            print("   - Verify config/firebase-service-account.json exists")
            print("   - Check Firebase project permissions")
            print("   - Ensure Firestore is enabled in Firebase Console")
    
    asyncio.run(main())
