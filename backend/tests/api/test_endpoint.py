#!/usr/bin/env python3
"""
Test script for the events/extract API endpoint.
Run this after starting the FastAPI server to test the endpoint.
"""

import requests
import json
from datetime import datetime

def test_extract_endpoint(use_auth=False, auth_token=None):
    """Test the events/extract API endpoint with various examples"""
    url = "http://localhost:8000/v1/events/extract"
    
    # Prepare headers
    headers = {"Content-Type": "application/json"}
    if use_auth and auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    
    test_cases = [
        {
            "name": "Corporate Networking Event",
            "data": {
                "text": "I want to plan a corporate networking event for 150 people in downtown Atlanta on March 15th, 2024 from 6-8 PM at the Georgia Tech Hotel and Conference Center. It should be a cocktail reception with light appetizers.",
                "time_now": datetime.now().isoformat()
            }
        },
        {
            "name": "Team Meeting",
            "data": {
                "text": "Team meeting tomorrow at 2 PM in the conference room",
                "time_now": datetime.now().isoformat()
            }
        },
        {
            "name": "Birthday Party",
            "data": {
                "text": "Birthday party for Sarah on Saturday all day at Central Park",
                "time_now": datetime.now().isoformat()
            }
        },
        {
            "name": "Wedding Reception",
            "data": {
                "text": "Wedding reception for 200 guests on June 20th, 2024 at 5 PM at the Grand Ballroom in New York City",
                "time_now": datetime.now().isoformat()
            }
        }
    ]
    
    auth_status = "with authentication" if use_auth else "without authentication"
    print(f"🚀 Testing Events Extract API Endpoint ({auth_status})")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 TEST CASE {i}: {test_case['name']}")
        print("-" * 40)
        print(f"Input: {test_case['data']['text']}")
        print("-" * 40)
        
        try:
            response = requests.post(url, json=test_case['data'], headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                print("✅ SUCCESS!")
                print(f"Event Name: {result['name']}")
                print(f"Description: {result['description']}")
                print(f"Start Time: {result['start_time']['value']} ({result['start_time']['timezone']})")
                print(f"All Day: {result['all_day']}")
                print(f"Duration: {result['duration_minutes']} minutes")
                print(f"Location: {result['location']['raw']}")
                if result['location']['normalized']['venue']:
                    print(f"Venue: {result['location']['normalized']['venue']}")
                print(f"Attendees: {result['attendees']}")
                print(f"Event ID: {result['event_id']}")
            else:
                print(f"❌ FAILED - Status Code: {response.status_code}")
                print(f"Error: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ CONNECTION ERROR")
            print("Make sure the FastAPI server is running on http://localhost:8000")
            print("Start it with: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
            break
        except Exception as e:
            print(f"❌ ERROR: {e}")
    
    print("\n" + "=" * 60)
    print("🏁 Testing Complete!")

def test_health_endpoint():
    """Test the health endpoint"""
    print("🏥 Testing Health Endpoint")
    print("=" * 40)
    
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            result = response.json()
            print("✅ Health check successful!")
            print(f"Status: {result['status']}")
            print(f"Firebase initialized: {result['firebase_initialized']}")
            print(f"Environment: {result['environment']}")
        else:
            print(f"❌ Health check failed - Status Code: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")

if __name__ == "__main__":
    print("🧪 EventAI Backend Test Suite")
    print("=" * 50)
    
    # Test health endpoint first
    test_health_endpoint()
    print("\n")
    
    # Test extract endpoint without authentication
    test_extract_endpoint(use_auth=False)
    
    print("\n" + "=" * 50)
    print("💡 To test with authentication, use:")
    print("   test_extract_endpoint(use_auth=True, auth_token='your_firebase_token')")
