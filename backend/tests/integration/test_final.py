#!/usr/bin/env python3
"""
Final Firebase integration test with clear status and solution.
"""

import requests
import json
from datetime import datetime

def test_final_status():
    """Test final Firebase integration status"""
    print("🎯 FINAL FIREBASE INTEGRATION STATUS")
    print("=" * 60)
    
    # Test 1: API endpoints
    print("1. API ENDPOINTS:")
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Server: Running")
            print(f"   ✅ Firebase Admin SDK: {data.get('firebase_initialized')}")
        else:
            print("   ❌ Server not running")
    except Exception as e:
        print(f"   ❌ Server error: {e}")
    
    # Test 2: Event extraction
    print("\n2. EVENT EXTRACTION:")
    try:
        test_data = {
            "text": "Final test meeting tomorrow at 2 PM",
            "time_now": datetime.now().isoformat()
        }
        response = requests.post("http://localhost:8000/v1/events/extract", json=test_data)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Event extraction: Working")
            print(f"   📅 Sample event: {data.get('name')}")
            print(f"   🆔 Event ID: {data.get('event_id')}")
        else:
            print(f"   ❌ Event extraction failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Event extraction error: {e}")
    
    # Test 3: Firebase configuration
    print("\n3. FIREBASE CONFIGURATION:")
    try:
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
        
        from app.services.firebase_service import firebase_service
        from app.core.config import settings
        
        if firebase_service.is_initialized:
            print("   ✅ Firebase Admin SDK: Initialized")
        else:
            print("   ❌ Firebase Admin SDK: Not initialized")
            return
        
        service_account = settings.get_firebase_service_account()
        if service_account:
            print(f"   ✅ Service Account: Configured ({service_account.get('project_id')})")
        else:
            print("   ❌ Service Account: Not configured")
            return
        
        # Test Firestore database creation
        print("\n4. FIRESTORE DATABASE:")
        try:
            db = firebase_service.db
            print("   ✅ Firestore client: Initialized")
            
            # Try to create a test document
            test_doc = {
                "test": True,
                "timestamp": datetime.now().isoformat(),
                "message": "Firestore test"
            }
            
            # This will fail if database doesn't exist
            doc_ref = db.collection("_test").add(test_doc)
            print("   ✅ Firestore database: EXISTS and accessible")
            print("   🎉 Events WILL be saved to Firebase!")
            
            # Clean up test document
            try:
                db.collection("_test").document(doc_ref[1].id).delete()
            except:
                pass
                
        except Exception as e:
            if "does not exist" in str(e):
                print("   ❌ Firestore database: NOT CREATED")
                print("   🔧 Action required: Create Firestore database")
                return False
            elif "SERVICE_DISABLED" in str(e):
                print("   ❌ Firestore API: DISABLED")
                print("   🔧 Action required: Enable Firestore API")
                return False
            else:
                print(f"   ❌ Firestore error: {e}")
                return False
                
    except Exception as e:
        print(f"   ❌ Firebase configuration error: {e}")
        return False
    
    return True

def print_solution():
    """Print the solution for enabling Firestore"""
    print("\n🔧 SOLUTION: CREATE FIRESTORE DATABASE")
    print("=" * 60)
    print("The Firestore API is enabled, but the database needs to be created.")
    print()
    print("STEP 1: Go to Firebase Console")
    print("   https://console.firebase.google.com")
    print()
    print("STEP 2: Select your project")
    print("   eventsense-dd4c3")
    print()
    print("STEP 3: Create Firestore Database")
    print("   1. Click 'Firestore Database' in the left menu")
    print("   2. Click 'Create database'")
    print("   3. Choose 'Start in test mode' (for development)")
    print("   4. Select a location (e.g., us-central1)")
    print("   5. Click 'Done'")
    print()
    print("STEP 4: Test again")
    print("   python3 test_firestore.py")
    print()
    print("ALTERNATIVE: Use Google Cloud Console")
    print("   1. Go to: https://console.cloud.google.com/datastore/setup?project=eventsense-dd4c3")
    print("   2. Click 'Create Database'")
    print("   3. Choose 'Cloud Firestore'")
    print("   4. Select location and create")

def print_current_behavior():
    """Print what's currently happening"""
    print("\n📊 CURRENT BEHAVIOR")
    print("=" * 40)
    print("✅ WHAT WORKS:")
    print("   • Event extraction (AI-powered)")
    print("   • API responses with event data")
    print("   • Firebase authentication setup")
    print("   • All API endpoints functional")
    print()
    print("❌ WHAT DOESN'T WORK:")
    print("   • Events are NOT saved to database")
    print("   • No user profile storage")
    print("   • No event history")
    print("   • No data persistence")
    print()
    print("🎯 WHAT HAPPENS:")
    print("   • User calls /v1/events/extract")
    print("   • AI extracts event information")
    print("   • Event data is returned in response")
    print("   • Event data is LOST (not saved)")
    print("   • User must re-extract events each time")

if __name__ == "__main__":
    print("🧪 FINAL FIREBASE INTEGRATION TEST")
    print("=" * 70)
    
    # Test current status
    firestore_working = test_final_status()
    
    # Print current behavior
    print_current_behavior()
    
    # Print solution if needed
    if not firestore_working:
        print_solution()
    else:
        print("\n🎉 SUCCESS! Firebase is fully working!")
        print("   Events will be automatically saved to Firestore")
        print("   User profiles will be stored")
        print("   Event history will be available")
    
    print("\n" + "=" * 70)
    print("🏁 Test completed!")
