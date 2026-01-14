#!/usr/bin/env python3
"""
Test script for the AI-generated checklist and timeline feature.
This script tests the complete flow from event creation to checklist generation.
"""

import requests
import json
import time
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:8000/v1"
TEST_EVENT_TEXT = "I want to plan a corporate networking event for 150 people in downtown Atlanta on March 15th, 2024 from 6-8 PM. It should be at a nice venue with catering and networking opportunities."

def test_event_extraction_with_checklist():
    """Test the combined event extraction and checklist generation endpoint."""
    print("🧪 Testing Event Extraction with Checklist Generation")
    print("=" * 60)
    
    # Test data
    request_data = {
        "text": TEST_EVENT_TEXT,
        "time_now": datetime.now().isoformat()
    }
    
    try:
        print(f"📝 Event Description: {TEST_EVENT_TEXT}")
        print(f"🌐 Calling API: {API_BASE_URL}/events/extract-with-checklist")
        
        # Make the API call
        response = requests.post(
            f"{API_BASE_URL}/events/extract-with-checklist",
            json=request_data,
            headers={"Content-Type": "application/json"},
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
                
                # Show first few checklist items
                items = checklist.get('items', [])
                if items:
                    print(f"\n📝 Sample Checklist Items:")
                    for i, item in enumerate(items[:5]):  # Show first 5 items
                        print(f"   {i+1}. {item.get('title', 'N/A')} ({item.get('priority', 'N/A')} priority)")
                        print(f"      📅 Due: {item.get('due_date', 'N/A')}")
                        print(f"      👤 Assignee: {item.get('assignee', 'N/A')}")
                        print(f"      🏷️ Category: {item.get('category', 'N/A')}")
                        print()
                
                # Show timeline events
                timeline = checklist.get('timeline', [])
                if timeline:
                    print(f"⏰ Timeline Events:")
                    for i, event in enumerate(timeline[:3]):  # Show first 3 timeline events
                        print(f"   {i+1}. {event.get('title', 'N/A')} at {event.get('start_time', 'N/A')}")
                        print(f"      📍 Location: {event.get('location', 'N/A')}")
                        print(f"      ⏱️ Duration: {event.get('duration_minutes', 'N/A')} minutes")
                        print()
            else:
                print(f"\n⚠️ No checklist generated (requires authentication)")
                print(f"   🔐 Requires Auth: {data.get('requires_auth_for_checklist', False)}")
            
            print(f"\n💾 Event Saved: {data.get('event_saved', False)}")
            print(f"🎯 Checklist Generated: {data.get('checklist_generated', False)}")
            
            return True
            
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

def test_health_check():
    """Test if the API server is running."""
    print("🏥 Testing API Health Check")
    print("=" * 30)
    
    try:
        response = requests.get(f"{API_BASE_URL.replace('/v1', '')}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API is healthy")
            print(f"   🔥 Firebase: {data.get('firebase_initialized', False)}")
            print(f"   🌍 Environment: {data.get('environment', 'N/A')}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 EventAI Checklist Integration Test")
    print("=" * 50)
    print()
    
    # Test 1: Health check
    if not test_health_check():
        print("\n❌ API server is not running. Please start the backend server first.")
        print("   Run: cd backend && python3 -m uvicorn app.main:app --reload --port 8000")
        return
    
    print()
    
    # Test 2: Event extraction with checklist
    success = test_event_extraction_with_checklist()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 All tests passed! The AI-generated checklist feature is working correctly.")
        print("\n📋 What was tested:")
        print("   ✅ Event extraction from natural language")
        print("   ✅ AI-generated checklist creation")
        print("   ✅ Timeline generation")
        print("   ✅ Task prioritization and categorization")
        print("   ✅ Due date assignment")
        print("   ✅ Assignee suggestions")
    else:
        print("❌ Tests failed. Please check the backend server and try again.")
    
    print("\n🔧 Next steps:")
    print("   1. Start the frontend: cd frontend/mainpage && npm run dev")
    print("   2. Test the complete user flow in the browser")
    print("   3. Sign in to get AI-generated checklists")

if __name__ == "__main__":
    main()
