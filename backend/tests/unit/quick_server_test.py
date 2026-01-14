#!/usr/bin/env python3
"""
Quick server test script.
This script tests if the server is running and Firebase is properly configured.
"""

import requests
import sys

def test_server():
    """Test if the server is running and properly configured"""
    print("🚀 EventAI Backend Server Test")
    print("=" * 40)
    
    try:
        # Test root endpoint
        print("1. Testing root endpoint...")
        response = requests.get("http://localhost:8000/")
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Server is running")
            print(f"   📋 Message: {data.get('message', 'N/A')}")
            print(f"   🔥 Firebase initialized: {data.get('firebase_initialized', 'N/A')}")
            print(f"   📦 Version: {data.get('version', 'N/A')}")
        else:
            print(f"   ❌ Server error - Status: {response.status_code}")
            return False
        
        # Test health endpoint
        print("\n2. Testing health endpoint...")
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Health check passed")
            print(f"   📊 Status: {data.get('status', 'N/A')}")
            print(f"   🔥 Firebase: {data.get('firebase_initialized', 'N/A')}")
            print(f"   🌍 Environment: {data.get('environment', 'N/A')}")
        else:
            print(f"   ❌ Health check failed - Status: {response.status_code}")
            return False
        
        # Test events extract endpoint (without auth)
        print("\n3. Testing events extract endpoint...")
        test_data = {
            "text": "Quick test meeting tomorrow at 2 PM",
            "time_now": "2024-01-15T10:00:00Z"
        }
        response = requests.post("http://localhost:8000/v1/events/extract", json=test_data)
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Event extraction working")
            print(f"   📅 Event: {data.get('name', 'N/A')}")
            print(f"   🆔 Event ID: {data.get('event_id', 'N/A')}")
        else:
            print(f"   ❌ Event extraction failed - Status: {response.status_code}")
            print(f"   📝 Error: {response.text}")
            return False
        
        print("\n" + "=" * 40)
        print("🎉 All tests passed! Server is working correctly.")
        print("\n📚 Available endpoints:")
        print("   - GET  / (root)")
        print("   - GET  /health")
        print("   - POST /v1/events/extract (optional auth)")
        print("   - GET  /v1/events (requires auth)")
        print("   - GET  /v1/user/profile (requires auth)")
        print("   - GET  /docs (API documentation)")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed!")
        print("   Make sure the server is running:")
        print("   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_server()
    sys.exit(0 if success else 1)
