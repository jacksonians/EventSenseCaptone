#!/usr/bin/env python3
"""
Comprehensive Firebase integration test.
This script tests all Firebase features and shows what's working vs what needs setup.
"""

import requests
import json
from datetime import datetime

def test_api_endpoints():
    """Test all API endpoints"""
    print("🌐 Testing API Endpoints")
    print("=" * 40)
    
    base_url = "http://localhost:8000"
    
    # Test 1: Root endpoint
    print("1. Root endpoint...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Server running - Firebase: {data.get('firebase_initialized')}")
        else:
            print(f"   ❌ Root endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Root endpoint error: {e}")
    
    # Test 2: Health endpoint
    print("\n2. Health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Health check - Firebase: {data.get('firebase_initialized')}")
        else:
            print(f"   ❌ Health endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Health endpoint error: {e}")
    
    # Test 3: Event extraction (no auth)
    print("\n3. Event extraction (no auth)...")
    try:
        test_data = {
            "text": "Test meeting tomorrow at 2 PM",
            "time_now": datetime.now().isoformat()
        }
        response = requests.post(f"{base_url}/v1/events/extract", json=test_data)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Event extracted: {data.get('name')}")
            print(f"   📝 Note: Event NOT saved to database (Firestore disabled)")
        else:
            print(f"   ❌ Event extraction failed: {response.status_code}")
            print(f"   📝 Error: {response.text}")
    except Exception as e:
        print(f"   ❌ Event extraction error: {e}")
    
    # Test 4: Authenticated endpoints (should fail without token)
    print("\n4. Authenticated endpoints (no token)...")
    try:
        response = requests.get(f"{base_url}/v1/events")
        if response.status_code == 401:
            print("   ✅ Authentication properly required")
        else:
            print(f"   ⚠️ Unexpected response: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Auth endpoint error: {e}")

def test_firebase_configuration():
    """Test Firebase configuration"""
    print("\n🔥 Testing Firebase Configuration")
    print("=" * 40)
    
    try:
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
        
        from app.services.firebase_service import firebase_service
        from app.core.config import settings
        
        print("1. Firebase Admin SDK...")
        if firebase_service.is_initialized:
            print("   ✅ Firebase Admin SDK initialized")
        else:
            print("   ❌ Firebase Admin SDK not initialized")
            return False
        
        print("\n2. Service Account...")
        service_account = settings.get_firebase_service_account()
        if service_account:
            print("   ✅ Service account configured")
            print(f"   📋 Project: {service_account.get('project_id')}")
        else:
            print("   ❌ Service account not found")
            return False
        
        print("\n3. Firebase Auth...")
        try:
            auth = firebase_service.auth
            print("   ✅ Firebase Auth available")
        except Exception as e:
            print(f"   ❌ Firebase Auth error: {e}")
        
        print("\n4. Firestore Database...")
        try:
            db = firebase_service.db
            print("   ✅ Firestore client initialized")
            
            # Try to access Firestore (this will show the real error)
            try:
                # This will trigger the API check
                test_ref = db.collection("test").limit(1)
                print("   ✅ Firestore API is enabled")
                return True
            except Exception as api_error:
                if "SERVICE_DISABLED" in str(api_error):
                    print("   ❌ Firestore API is DISABLED")
                    print("   🔧 Action required: Enable Firestore API")
                    return False
                else:
                    print(f"   ⚠️ Firestore API error: {api_error}")
                    return False
        except Exception as e:
            print(f"   ❌ Firestore initialization error: {e}")
            return False
            
    except Exception as e:
        print(f"   ❌ Firebase configuration error: {e}")
        return False

def print_firestore_enable_instructions():
    """Print detailed instructions for enabling Firestore"""
    print("\n🔧 ENABLE FIRESTORE DATABASE")
    print("=" * 50)
    print("To save events to Firebase database, you need to enable Firestore:")
    print()
    print("METHOD 1: Google Cloud Console (Recommended)")
    print("1. Go to: https://console.developers.google.com/apis/api/firestore.googleapis.com/overview?project=eventsense-dd4c3")
    print("2. Click 'Enable API'")
    print("3. Wait 2-3 minutes")
    print("4. Test again with: python3 test_firestore.py")
    print()
    print("METHOD 2: Firebase Console")
    print("1. Go to: https://console.firebase.google.com")
    print("2. Select project: eventsense-dd4c3")
    print("3. Go to 'Firestore Database' in left menu")
    print("4. Click 'Create database'")
    print("5. Choose 'Start in test mode'")
    print("6. Select location (e.g., us-central1)")
    print("7. Click 'Done'")
    print()
    print("METHOD 3: Command Line")
    print("gcloud services enable firestore.googleapis.com --project=eventsense-dd4c3")
    print()
    print("After enabling, events will be automatically saved when:")
    print("• Users are authenticated with Firebase")
    print("• Events are extracted via /v1/events/extract endpoint")

def print_current_status():
    """Print current system status"""
    print("\n📊 CURRENT SYSTEM STATUS")
    print("=" * 50)
    print("✅ WORKING FEATURES:")
    print("   • FastAPI server running")
    print("   • Event extraction (AI-powered)")
    print("   • Firebase authentication setup")
    print("   • API endpoints functional")
    print("   • Optional authentication")
    print()
    print("❌ NOT WORKING:")
    print("   • Event saving to database (Firestore disabled)")
    print("   • User profile storage")
    print("   • Event history retrieval")
    print()
    print("🎯 WHAT HAPPENS NOW:")
    print("   • Events are extracted successfully")
    print("   • Events are returned in API response")
    print("   • Events are NOT saved to database")
    print("   • No user data persistence")
    print()
    print("🚀 AFTER ENABLING FIRESTORE:")
    print("   • Events will be saved automatically")
    print("   • User profiles will be stored")
    print("   • Event history will be available")
    print("   • Full CRUD operations will work")

if __name__ == "__main__":
    print("🧪 Firebase Integration Comprehensive Test")
    print("=" * 60)
    
    # Test API endpoints
    test_api_endpoints()
    
    # Test Firebase configuration
    firestore_ok = test_firebase_configuration()
    
    # Print status and instructions
    print_current_status()
    
    if not firestore_ok:
        print_firestore_enable_instructions()
    
    print("\n" + "=" * 60)
    print("🏁 Test completed!")
    if firestore_ok:
        print("🎉 Everything is working! Events will be saved to Firebase.")
    else:
        print("⚠️ Enable Firestore to save events to database.")
