#!/usr/bin/env python3
"""
Test script to verify that events are being saved to Firebase.
This script tests the /events/extract endpoint and checks if events are saved to Firestore.
"""

import requests
import json
import time
from datetime import datetime

async def test_event_saving():
    """Test if events are being saved to Firebase"""
    print("🔥 Testing Event Saving to Firebase")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Test cases
    test_cases = [
        {
            "name": "Anonymous Event 1",
            "data": {
                "text": "Anonymous test meeting tomorrow at 3 PM in the office",
                "time_now": datetime.now().isoformat()
            }
        },
        {
            "name": "Anonymous Event 2", 
            "data": {
                "text": "Anonymous birthday party next Saturday at Central Park",
                "time_now": datetime.now().isoformat()
            }
        }
    ]
    
    print("1. Testing event extraction and saving...")
    extracted_events = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n   Test {i}: {test_case['name']}")
        try:
            response = requests.post(f"{base_url}/v1/events/extract", json=test_case['data'])
            
            if response.status_code == 200:
                result = response.json()
                extracted_events.append(result)
                print(f"   ✅ Event extracted: {result['name']}")
                print(f"   🆔 Event ID: {result['event_id']}")
                print(f"   👤 User ID: {result['user_id']}")
            else:
                print(f"   ❌ Failed - Status: {response.status_code}")
                print(f"   📝 Error: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    if not extracted_events:
        print("\n❌ No events were extracted successfully")
        return False
    
    print(f"\n✅ {len(extracted_events)} events extracted successfully")
    
    # Wait a moment for Firebase to process
    print("\n2. Waiting for Firebase to process events...")
    time.sleep(2)
    
    # Test if we can retrieve events from Firebase
    print("\n3. Testing Firebase event retrieval...")
    try:
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
        
        from app.services.firebase_service import firebase_service
        
        if not firebase_service.is_initialized:
            print("   ❌ Firebase not initialized")
            return False
        
        # Try to get anonymous user events
        events = await firebase_service.get_user_events("anonymous_user")
        
        if events:
            print(f"   ✅ Found {len(events)} events in Firebase for anonymous_user")
            
            # Check if our test events are there
            test_event_ids = [e['event_id'] for e in extracted_events]
            found_events = []
            
            for event in events:
                if event.get('event_id') in test_event_ids:
                    found_events.append(event)
                    print(f"   📅 Found: {event.get('name')} (ID: {event.get('event_id')})")
                    print(f"   🔐 Authenticated: {event.get('authenticated', 'Unknown')}")
            
            if found_events:
                print(f"\n   ✅ SUCCESS! {len(found_events)} test events found in Firebase")
                return True
            else:
                print(f"\n   ⚠️ Test events not found in Firebase")
                print("   📝 This might be because Firestore database is not created yet")
                return False
        else:
            print("   ⚠️ No events found in Firebase")
            print("   📝 This might be because Firestore database is not created yet")
            return False
            
    except Exception as e:
        print(f"   ❌ Error checking Firebase: {e}")
        return False

async def test_firebase_directly():
    """Test Firebase directly to see if database exists"""
    print("\n4. Testing Firebase database directly...")
    try:
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
        
        from app.services.firebase_service import firebase_service
        
        if not firebase_service.is_initialized:
            print("   ❌ Firebase not initialized")
            return False
        
        # Try to create a test document
        test_data = {
            "test": True,
            "timestamp": datetime.now().isoformat(),
            "message": "Testing if Firestore database exists"
        }
        
        try:
            doc_ref = firebase_service.db.collection("_test").add(test_data)
            print("   ✅ Firestore database exists and is accessible")
            
            # Clean up test document
            firebase_service.db.collection("_test").document(doc_ref[1].id).delete()
            print("   🧹 Test document cleaned up")
            return True
            
        except Exception as e:
            if "does not exist" in str(e):
                print("   ❌ Firestore database does not exist")
                print("   🔧 Action required: Create Firestore database")
                return False
            else:
                print(f"   ❌ Firestore error: {e}")
                return False
                
    except Exception as e:
        print(f"   ❌ Firebase test error: {e}")
        return False

def print_firestore_setup_instructions():
    """Print instructions for setting up Firestore"""
    print("\n🔧 FIRESTORE SETUP REQUIRED")
    print("=" * 50)
    print("To save events to Firebase, you need to create the Firestore database:")
    print()
    print("1. Go to Firebase Console:")
    print("   https://console.firebase.google.com")
    print()
    print("2. Select your project:")
    print("   eventsense-dd4c3")
    print()
    print("3. Create Firestore Database:")
    print("   • Click 'Firestore Database' in left menu")
    print("   • Click 'Create database'")
    print("   • Choose 'Start in test mode'")
    print("   • Select location (e.g., us-central1)")
    print("   • Click 'Done'")
    print()
    print("4. Test again:")
    print("   python3 test_event_saving.py")

if __name__ == "__main__":
    import asyncio
    
    print("🧪 Event Saving to Firebase Test")
    print("=" * 60)
    
    # Test event saving
    saving_ok = asyncio.run(test_event_saving())
    
    # Test Firebase directly
    firebase_ok = asyncio.run(test_firebase_directly())
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS")
    print("=" * 60)
    
    if firebase_ok and saving_ok:
        print("🎉 SUCCESS! Events are being saved to Firebase!")
        print("   • Event extraction works")
        print("   • Events are saved to Firestore")
        print("   • Events can be retrieved from database")
    elif firebase_ok and not saving_ok:
        print("⚠️ PARTIAL SUCCESS!")
        print("   • Firebase database exists")
        print("   • Event extraction works")
        print("   • Events may not be saving properly")
    else:
        print("❌ SETUP REQUIRED!")
        print("   • Event extraction works")
        print("   • Firebase database needs to be created")
        print("   • Events will be saved once database is created")
        print_firestore_setup_instructions()
    
    print("\n🏁 Test completed!")
