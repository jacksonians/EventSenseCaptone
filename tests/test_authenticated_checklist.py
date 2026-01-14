#!/usr/bin/env python3
"""
Test script to verify checklist generation works with authentication.
This simulates what happens when a user is logged in.
"""

import requests
import json
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:8000/v1"
TEST_EVENT_TEXT = "I want to plan a corporate networking event for 150 people in downtown Atlanta on March 15th, 2024 from 6-8 PM. It should be at a nice venue with catering and networking opportunities."

def test_authenticated_checklist():
    """Test checklist generation with a mock authentication token."""
    print("🔐 Testing Authenticated Checklist Generation")
    print("=" * 50)
    
    # Mock authentication token (this would normally come from Firebase)
    mock_auth_token = "mock_auth_token_for_testing"
    
    request_data = {
        "text": TEST_EVENT_TEXT,
        "time_now": datetime.now().isoformat()
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {mock_auth_token}"
    }
    
    try:
        print(f"📝 Event Description: {TEST_EVENT_TEXT}")
        print(f"🔐 Using mock auth token: {mock_auth_token[:20]}...")
        print(f"🌐 Calling API: {API_BASE_URL}/events/extract-with-checklist")
        
        response = requests.post(
            f"{API_BASE_URL}/events/extract-with-checklist",
            json=request_data,
            headers=headers,
            timeout=30
        )
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Check event data
            event = data.get("event", {})
            print(f"\n✅ Event Extracted Successfully:")
            print(f"   📅 Name: {event.get('name', 'N/A')}")
            print(f"   📍 Location: {event.get('location', {}).get('raw', 'N/A')}")
            print(f"   👥 Attendees: {event.get('attendees', 'N/A')}")
            print(f"   ⏰ Duration: {event.get('duration_minutes', 'N/A')} minutes")
            
            # Check checklist data
            checklist = data.get("checklist")
            if checklist:
                print(f"\n🎯 Checklist Generated Successfully:")
                print(f"   📋 Total Tasks: {checklist.get('total_tasks', 0)}")
                print(f"   ✅ Completed Tasks: {checklist.get('completed_tasks', 0)}")
                print(f"   📈 Progress: {checklist.get('progress_percentage', 0):.1f}%")
                
                # Show all checklist items
                items = checklist.get('items', [])
                if items:
                    print(f"\n📝 Checklist Items:")
                    for i, item in enumerate(items, 1):
                        print(f"   {i:2d}. {item.get('title', 'N/A')}")
                        print(f"       Priority: {item.get('priority', 'N/A')}")
                        print(f"       Due: {item.get('due_date', 'N/A')}")
                        print(f"       Assignee: {item.get('assignee', 'N/A')}")
                        print(f"       Category: {item.get('category', 'N/A')}")
                        print()
                
                # Show timeline events
                timeline = checklist.get('timeline', [])
                if timeline:
                    print(f"⏰ Timeline Events:")
                    for i, event in enumerate(timeline, 1):
                        print(f"   {i}. {event.get('title', 'N/A')}")
                        print(f"      Time: {event.get('start_time', 'N/A')}")
                        print(f"      Duration: {event.get('duration_minutes', 'N/A')} minutes")
                        print(f"      Location: {event.get('location', 'N/A')}")
                        print()
                
                return True
            else:
                print(f"\n❌ No checklist generated")
                print(f"   🔐 Requires Auth: {data.get('requires_auth_for_checklist', False)}")
                print(f"   🎯 Checklist Generated: {data.get('checklist_generated', False)}")
                return False
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"📄 Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return False

def main():
    """Run the authenticated test."""
    print("🚀 Authenticated Checklist Generation Test")
    print("=" * 50)
    print()
    
    success = test_authenticated_checklist()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Checklist generation works with authentication!")
        print("\n💡 To see checklists in the UI:")
        print("   1. Make sure you're logged in to the frontend")
        print("   2. Create a new event using the Event AI page")
        print("   3. The checklist should appear in the Event Progress section")
    else:
        print("❌ Checklist generation failed even with authentication.")
        print("   This might indicate an issue with the backend authentication handling.")

if __name__ == "__main__":
    main()
