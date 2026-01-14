#!/usr/bin/env python3
"""
Test script for authenticated endpoints.
This script tests the user management and event management endpoints that require authentication.
"""

import requests
import json
from datetime import datetime

def test_authenticated_endpoints():
    """Test endpoints that require authentication"""
    base_url = "http://localhost:8000/v1"
    
    # You would need a real Firebase ID token for this to work
    # For now, this is just a template
    auth_token = "your_firebase_id_token_here"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}"
    }
    
    print("🔐 Testing Authenticated Endpoints")
    print("=" * 50)
    print("⚠️  Note: This test requires a valid Firebase ID token")
    print("   Get one from your frontend application or Firebase Auth")
    print("=" * 50)
    
    # Test user profile endpoint
    print("\n1. Testing GET /user/profile")
    try:
        response = requests.get(f"{base_url}/user/profile", headers=headers)
        if response.status_code == 200:
            print("✅ User profile retrieved successfully")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Failed - Status Code: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test user events endpoint
    print("\n2. Testing GET /events")
    try:
        response = requests.get(f"{base_url}/events", headers=headers)
        if response.status_code == 200:
            events = response.json()
            print(f"✅ User events retrieved successfully ({len(events)} events)")
            for event in events[:3]:  # Show first 3 events
                print(f"   - {event.get('name', 'Unnamed Event')} ({event.get('event_id', 'No ID')})")
        else:
            print(f"❌ Failed - Status Code: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test user stats endpoint
    print("\n3. Testing GET /user/stats")
    try:
        response = requests.get(f"{base_url}/user/stats", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            print("✅ User stats retrieved successfully")
            print(f"   Total events: {stats.get('total_events', 0)}")
            print(f"   Recent events: {stats.get('recent_events', 0)}")
        else:
            print(f"❌ Failed - Status Code: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 Authenticated endpoint testing complete!")
    print("\n💡 To test with a real token:")
    print("   1. Get a Firebase ID token from your frontend")
    print("   2. Replace 'your_firebase_id_token_here' in this script")
    print("   3. Run the script again")

if __name__ == "__main__":
    test_authenticated_endpoints()
