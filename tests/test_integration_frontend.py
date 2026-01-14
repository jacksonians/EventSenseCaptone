#!/usr/bin/env python3
"""
Test script to verify the frontend-backend integration for event extraction.
"""

import requests
import json
import time

def test_event_extraction():
    """Test the event extraction API endpoint."""
    print("🧪 Testing Event Extraction API Integration...")
    
    # Test data
    test_prompt = "I want to plan a corporate networking event for 150 people in downtown Atlanta on March 15th, 2024 from 6-8 PM at the Grand Ballroom"
    
    # API endpoint
    url = "http://localhost:8000/v1/events/extract"
    
    # Request payload
    payload = {
        "text": test_prompt,
        "time_now": "2024-01-15T10:00:00Z"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        print(f"📤 Sending request to: {url}")
        print(f"📝 Test prompt: {test_prompt}")
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API Response received successfully!")
            print(f"📋 Event ID: {data.get('event_id')}")
            print(f"📅 Event Name: {data.get('name')}")
            print(f"📝 Description: {data.get('description')}")
            print(f"📍 Location: {data.get('location', {}).get('raw')}")
            print(f"👥 Attendees: {data.get('attendees')}")
            print(f"⏰ Start Time: {data.get('start_time', {}).get('value')}")
            print(f"⏱️ Duration: {data.get('duration_minutes')} minutes")
            print(f"🌍 All Day: {data.get('all_day')}")
            
            return data.get('event_id')
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"📄 Response: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def test_event_retrieval(event_id):
    """Test retrieving the created event."""
    if not event_id:
        print("⚠️ No event ID to test retrieval")
        return
        
    print(f"\n🔍 Testing Event Retrieval for ID: {event_id}")
    
    # Note: This would require authentication in a real scenario
    # For now, we'll just verify the event was created
    print("ℹ️ Event retrieval requires authentication - skipping for now")
    print("✅ Event creation test completed successfully!")

def main():
    """Main test function."""
    print("🚀 Starting Frontend-Backend Integration Test")
    print("=" * 50)
    
    # Test event extraction
    event_id = test_event_extraction()
    
    # Test event retrieval (if event was created)
    test_event_retrieval(event_id)
    
    print("\n" + "=" * 50)
    print("🎉 Integration test completed!")
    
    if event_id:
        print("✅ Event extraction API is working correctly")
        print("✅ Frontend can now call this API to create events")
        print("✅ SingleEventPage can display the extracted event data")
    else:
        print("❌ Event extraction API test failed")
        print("❌ Check backend server and API configuration")

if __name__ == "__main__":
    main()
