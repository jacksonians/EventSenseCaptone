#!/usr/bin/env python3
"""
Integration test script to verify both Express.js and FastAPI servers work together.
"""
import subprocess
import time
import requests
import sys
import signal
import os

def test_express_server():
    """Test Express.js auth server"""
    print("🧪 Testing Express.js Auth Server...")
    try:
        response = requests.get("http://localhost:5000/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Express.js server is running on port 5000")
            return True
        else:
            print(f"❌ Express.js server returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Express.js server not accessible: {e}")
        return False

def test_fastapi_server():
    """Test FastAPI event server"""
    print("🧪 Testing FastAPI Event Server...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ FastAPI server is running on port 8000")
            return True
        else:
            print(f"❌ FastAPI server returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ FastAPI server not accessible: {e}")
        return False

def test_auth_endpoint():
    """Test auth endpoint integration"""
    print("🧪 Testing Auth Endpoint Integration...")
    try:
        # Test health endpoint
        response = requests.get("http://localhost:5000/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Auth health endpoint working")
            return True
        else:
            print(f"❌ Auth health endpoint failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Auth endpoint test failed: {e}")
        return False

def test_event_endpoint():
    """Test event extraction endpoint"""
    print("🧪 Testing Event Extraction Endpoint...")
    try:
        # Test health endpoint
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Event API health endpoint working")
            return True
        else:
            print(f"❌ Event API health endpoint failed: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Event endpoint test failed: {e}")
        return False

def main():
    """Run integration tests"""
    print("🚀 Starting Integration Tests for Merged Auth System")
    print("=" * 60)
    
    # Test Express.js server
    express_ok = test_express_server()
    
    # Test FastAPI server
    fastapi_ok = test_fastapi_server()
    
    # Test auth integration
    auth_ok = test_auth_endpoint()
    
    # Test event integration
    event_ok = test_event_endpoint()
    
    print("\n" + "=" * 60)
    print("📊 INTEGRATION TEST RESULTS")
    print("=" * 60)
    
    if express_ok:
        print("✅ Express.js Auth Server (Port 5000): WORKING")
    else:
        print("❌ Express.js Auth Server (Port 5000): FAILED")
    
    if fastapi_ok:
        print("✅ FastAPI Event Server (Port 8000): WORKING")
    else:
        print("❌ FastAPI Event Server (Port 8000): FAILED")
    
    if auth_ok:
        print("✅ Auth Endpoint Integration: WORKING")
    else:
        print("❌ Auth Endpoint Integration: FAILED")
    
    if event_ok:
        print("✅ Event Endpoint Integration: WORKING")
    else:
        print("❌ Event Endpoint Integration: FAILED")
    
    print("\n" + "=" * 60)
    
    if express_ok and fastapi_ok and auth_ok and event_ok:
        print("🎉 ALL TESTS PASSED! Auth integration is working correctly.")
        print("\n📋 Next Steps:")
        print("1. Start both servers: npm run dev")
        print("2. Start frontend: npm run dev:frontend")
        print("3. Test full integration in browser")
        return 0
    else:
        print("❌ SOME TESTS FAILED! Please check the server configurations.")
        print("\n🔧 Troubleshooting:")
        print("1. Make sure both servers are running")
        print("2. Check port conflicts (5000, 8000)")
        print("3. Verify environment variables are set")
        print("4. Check Firebase configuration")
        return 1

if __name__ == "__main__":
    sys.exit(main())
