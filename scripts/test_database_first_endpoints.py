#!/usr/bin/env python3
"""
Test script for new Database-First category endpoints
"""

import requests
import json
import sys

# Configuration
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

def test_category_endpoints():
    """Test the new category-specific endpoints"""
    
    print("🧪 Testing Database-First Category Endpoints")
    print("=" * 50)
    
    # Test 1: Get attendance category
    print("\n1. Testing GET /settings/database-first/attendance")
    try:
        response = requests.get(f"{API_BASE}/settings/database-first/attendance")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET attendance category successful: {data}")
        elif response.status_code == 404:
            print("❌ GET attendance category: 404 Not Found (endpoint may not be implemented)")
        else:
            print(f"❌ GET attendance category failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ GET attendance category error: {e}")
    
    # Test 2: Update attendance category
    print("\n2. Testing PUT /settings/database-first/attendance")
    test_data = {
        "work_start_time": "06:00",
        "work_end_time": "16:00", 
        "entry_deadline": "08:00",
        "grace_limit": "08:20",
        "allow_early_out": True
    }
    
    try:
        response = requests.put(
            f"{API_BASE}/settings/database-first/attendance",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ PUT attendance category successful: {data}")
        elif response.status_code == 404:
            print("❌ PUT attendance category: 404 Not Found (endpoint may not be implemented)")
        else:
            print(f"❌ PUT attendance category failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ PUT attendance category error: {e}")
    
    # Test 3: Get all settings (should work)
    print("\n3. Testing GET /settings/database-first (all settings)")
    try:
        response = requests.get(f"{API_BASE}/settings/database-first")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET all settings successful: {len(data.get('settings', []))} settings loaded")
        else:
            print(f"❌ GET all settings failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ GET all settings error: {e}")

def test_terminal_creation():
    """Test terminal creation to check if schema is fixed"""
    
    print("\n\n🧪 Testing Terminal Creation")
    print("=" * 30)
    
    terminal_data = {
        "id": "Test1",
        "name": "Test Terminal",
        "ip": "192.168.1.100",
        "port": 80,
        "location": "Test Location",
        "ehome_port": 7660,
        "ehome_server_ip": "192.168.1.100",
        "ehome_device_account": "admin",
        "ehome_key": "test123",
        "campus": "KINYUMBA"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/settings/terminal",
            json=terminal_data,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Terminal creation successful: {data}")
        elif response.status_code == 500:
            print("❌ Terminal creation: 500 Internal Server Error (schema issue)")
            print("   Run: python backend/scripts/fix_biometric_terminals_schema.py")
        else:
            print(f"❌ Terminal creation failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Terminal creation error: {e}")

if __name__ == "__main__":
    print("🚀 Starting Database-First API Tests")
    print(f"📍 Target: {BASE_URL}")
    
    # Test endpoints
    test_category_endpoints()
    test_terminal_creation()
    
    print("\n" + "=" * 50)
    print("🏁 Test Complete")
    print("\n💡 If endpoints return 404, restart the backend server:")
    print("   cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print("\n💡 If terminal creation fails with schema error, run:")
    print("   python backend/scripts/fix_biometric_terminals_schema.py")
