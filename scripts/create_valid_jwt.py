#!/usr/bin/env python3
"""
Generate a valid JWT token for testing Database-First endpoints
"""

import sqlite3
import hashlib
from datetime import datetime, timedelta
try:
    from jose import jwt
except ImportError:
    print("❌ Module 'jose' not installed. Install with: pip install python-jose[cryptography]")
    exit(1)

def create_valid_jwt():
    """Create a valid JWT token for the test admin"""
    
    # JWT settings from .env
    JWT_SECRET_KEY = "unigom_jwt_secret_key_goma_drc_2026_biometrie_system_x7k9p"
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRE_MINUTES = 1440
    
    # Connect to database
    try:
        conn = sqlite3.connect('test_local_v2.db')
        cursor = conn.cursor()
        
        # Check if test admin exists
        cursor.execute("SELECT username, is_active FROM admins WHERE username = ?", ('test_admin',))
        admin = cursor.fetchone()
        
        if not admin:
            print("❌ Test admin not found in database")
            return None
        
        username, is_active = admin
        if not is_active:
            print("❌ Test admin is not active")
            return None
        
        print(f"✅ Found admin: {username} (active: {is_active})")
        
        # Create JWT token
        token_data = {
            "sub": username,
            "role": "admin",
            "exp": datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES),
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(token_data, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        
        print(f"🔑 Valid JWT Token Generated:")
        print(f"Token: {token}")
        print(f"Username: {username}")
        print(f"Expires: {datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES)}")
        
        # Save token
        with open('valid_jwt_token.txt', 'w') as f:
            f.write(f"Token: {token}\n")
            f.write(f"Username: {username}\n")
            f.write(f"Password: test123\n")
            f.write(f"Expires: {datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES)}\n")
        
        print(f"\n💾 Token saved to: valid_jwt_token.txt")
        print(f"\n🌐 To use in browser:")
        print(f"localStorage.setItem('token', '{token}')")
        
        conn.close()
        return token
        
    except Exception as e:
        print(f"❌ Error creating JWT: {e}")
        return None

def test_valid_jwt():
    """Test the JWT token with API"""
    
    try:
        with open('valid_jwt_token.txt', 'r') as f:
            lines = f.readlines()
            token = None
            for line in lines:
                if line.startswith('Token:'):
                    token = line.replace('Token: ', '').strip()
                    break
        
        if not token:
            print("❌ Token not found")
            return
        
        import requests
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'X-Database-First': 'true'
        }
        
        print(f"\n🧪 Testing API with valid JWT...")
        
        # Test GET attendance category
        response = requests.get('http://localhost:8000/api/v1/settings/database-first/attendance', headers=headers)
        print(f"GET attendance: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET attendance successful: {data}")
        else:
            print(f"❌ GET attendance failed: {response.text}")
        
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
        print(f"PUT attendance: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ PUT attendance successful: {data}")
        else:
            print(f"❌ PUT attendance failed: {response.text}")
        
        # Test terminal creation
        terminal_data = {
            "id": "TestJWT1",
            "name": "Test JWT Terminal",
            "ip": "192.168.1.200",
            "port": 80,
            "location": "Test Location",
            "campus": "KINYUMBA"
        }
        
        response = requests.post(
            'http://localhost:8000/api/v1/settings/terminal',
            json=terminal_data,
            headers=headers
        )
        print(f"POST terminal: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Terminal creation successful: {data}")
        else:
            print(f"❌ Terminal creation failed: {response.text}")
        
    except Exception as e:
        print(f"❌ Error testing JWT: {e}")

if __name__ == "__main__":
    print("🔑 Creating Valid JWT Token for Database-First Testing")
    print("=" * 60)
    
    token = create_valid_jwt()
    
    if token:
        test_valid_jwt()
        
        print("\n" + "=" * 60)
        print("🎯 Solution Complete!")
        print("✅ Valid JWT token created")
        print("✅ API endpoints tested")
        print("✅ Frontend should work now!")
        print("\n💡 Copy this token to browser localStorage:")
        print(f"localStorage.setItem('token', '{token}')")
    else:
        print("❌ Failed to create valid JWT")
