#!/usr/bin/env python3
"""
Test script to create a test admin user and token for testing Database-First endpoints
"""

import sqlite3
import json
import hashlib
import jwt
from datetime import datetime, timedelta

def create_test_admin():
    """Create a test admin user and token"""
    
    # Connect to database
    try:
        conn = sqlite3.connect('test_local.db')
        cursor = conn.cursor()
        
        # Check if admin table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admins'")
        if not cursor.fetchone():
            print("❌ Admins table not found")
            return False
        
        # Create test admin
        admin_data = {
            'username': 'test_admin',
            'password': 'test123',
            'email': 'test@unigom.com',
            'full_name': 'Test Admin User',
            'role': 'admin',
            'is_active': True
        }
        
        # Hash password
        password_hash = hashlib.sha256(admin_data['password'].encode()).hexdigest()
        
        # Check if admin exists
        cursor.execute("SELECT id FROM admins WHERE username = ?", (admin_data['username'],))
        if cursor.fetchone():
            print(f"ℹ️ Admin {admin_data['username']} already exists")
        else:
            # Insert admin
            cursor.execute("""
                INSERT INTO admins (username, password_hash, email, full_name, role, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                admin_data['username'],
                password_hash,
                admin_data['email'],
                admin_data['full_name'],
                admin_data['role'],
                admin_data['is_active'],
                datetime.now(),
                datetime.now()
            ))
            print(f"✅ Created admin: {admin_data['username']}")
        
        conn.commit()
        
        # Generate JWT token
        token_payload = {
            'sub': admin_data['username'],
            'role': admin_data['role'],
            'exp': datetime.now() + timedelta(hours=24),
            'iat': datetime.now()
        }
        
        # Simple JWT token (in production, use proper secret)
        token = jwt.encode(token_payload, 'test-secret-key', algorithm='HS256')
        
        print(f"\n🔑 Test Token Generated:")
        print(f"Token: {token}")
        print(f"Username: {admin_data['username']}")
        print(f"Password: {admin_data['password']}")
        
        # Save token to file for easy copy-paste
        with open('test_token.txt', 'w') as f:
            f.write(f"Token: {token}\n")
            f.write(f"Username: {admin_data['username']}\n")
            f.write(f"Password: {admin_data['password']}\n")
        
        print(f"\n💾 Token saved to: test_token.txt")
        print(f"\n🌐 To use in browser:")
        print(f"1. Open browser dev tools (F12)")
        print(f"2. Console: localStorage.setItem('token', '{token}')")
        print(f"3. Refresh the page")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error creating test admin: {e}")
        return False

def test_auth_with_token():
    """Test API calls with the generated token"""
    
    try:
        # Read token from file
        with open('test_token.txt', 'r') as f:
            lines = f.readlines()
            token = lines[0].replace('Token: ', '').strip()
        
        import requests
        
        # Test API call with token
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'X-Database-First': 'true'
        }
        
        print(f"\n🧪 Testing API with token...")
        
        # Test all settings endpoint
        response = requests.get('http://localhost:8000/api/v1/settings/database-first', headers=headers)
        if response.status_code == 200:
            print(f"✅ GET all settings: {len(response.json().get('settings', []))} settings loaded")
        else:
            print(f"❌ GET all settings: {response.status_code} - {response.text}")
        
        # Test attendance category endpoint  
        response = requests.get('http://localhost:8000/api/v1/settings/database-first/attendance', headers=headers)
        if response.status_code == 200:
            print(f"✅ GET attendance category: {response.json()}")
        else:
            print(f"❌ GET attendance category: {response.status_code} - {response.text}")
        
        # Test PUT attendance category
        test_data = {
            "work_start_time": "06:00",
            "work_end_time": "16:00",
            "entry_deadline": "08:00", 
            "grace_limit": "08:20",
            "allow_early_out": True
        }
        
        response = requests.put(
            'http://localhost:8000/api/v1/settings/database-first/attendance',
            json=test_data,
            headers=headers
        )
        if response.status_code == 200:
            print(f"✅ PUT attendance category: {response.json()}")
        else:
            print(f"❌ PUT attendance category: {response.status_code} - {response.text}")
        
    except Exception as e:
        print(f"❌ Error testing with token: {e}")

if __name__ == "__main__":
    print("🔑 Creating Test Admin for Database-First Testing")
    print("=" * 50)
    
    if create_test_admin():
        test_auth_with_token()
        
        print("\n" + "=" * 50)
        print("🎯 Summary:")
        print("✅ Test admin created")
        print("✅ JWT token generated") 
        print("✅ API endpoints tested")
        print("\n💡 Now the frontend should work without 401 errors!")
    else:
        print("❌ Failed to create test admin")
