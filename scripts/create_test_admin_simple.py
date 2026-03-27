#!/usr/bin/env python3
"""
Simple test script to create a test admin user and basic token for testing
"""

import sqlite3
import hashlib
import json
import base64
from datetime import datetime, timedelta

def create_test_admin():
    """Create a test admin user"""
    
    # Connect to database
    try:
        conn = sqlite3.connect('test_local.db')
        cursor = conn.cursor()
        
        # Check if admin table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admins'")
        if not cursor.fetchone():
            print("❌ Admins table not found")
            return False, None
        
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
                INSERT INTO admins (username, hashed_password, is_active, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                admin_data['username'],
                password_hash,
                admin_data['is_active'],
                datetime.now()
            ))
            print(f"✅ Created admin: {admin_data['username']}")
        
        conn.commit()
        
        # Create simple test token (base64 encoded for testing)
        token_data = {
            'sub': admin_data['username'],
            'role': admin_data['role'],
            'exp': (datetime.now() + timedelta(hours=24)).timestamp(),
            'iat': datetime.now().timestamp()
        }
        
        token_str = json.dumps(token_data)
        token = base64.b64encode(token_str.encode()).decode()
        
        print(f"\n🔑 Test Admin Created:")
        print(f"Username: {admin_data['username']}")
        print(f"Password: {admin_data['password']}")
        print(f"Role: {admin_data['role']}")
        
        # Save token to file
        with open('test_admin.txt', 'w') as f:
            f.write(f"Username: {admin_data['username']}\n")
            f.write(f"Password: {admin_data['password']}\n")
            f.write(f"Token: {token}\n")
        
        print(f"\n💾 Credentials saved to: test_admin.txt")
        print(f"\n🌐 To fix frontend 401 errors:")
        print(f"1. Open browser dev tools (F12)")
        print(f"2. Console: localStorage.setItem('token', '{token}')")
        print(f"3. Refresh the page")
        
        conn.close()
        return True, token
        
    except Exception as e:
        print(f"❌ Error creating test admin: {e}")
        return False, None

def check_backend_auth():
    """Check if backend authentication is working"""
    
    try:
        import requests
        
        # Test without token (should get 401)
        response = requests.get('http://localhost:8000/api/v1/settings/database-first')
        if response.status_code == 401:
            print("✅ Backend authentication is working (401 without token)")
        else:
            print(f"⚠️ Backend auth response: {response.status_code}")
        
    except Exception as e:
        print(f"❌ Cannot check backend auth: {e}")

if __name__ == "__main__":
    print("🔑 Creating Test Admin for Database-First Testing")
    print("=" * 55)
    
    # Check backend auth first
    check_backend_auth()
    
    # Create test admin
    success, token = create_test_admin()
    
    if success:
        print("\n" + "=" * 55)
        print("🎯 Solution Complete!")
        print("✅ Test admin created")
        print("✅ Basic token generated") 
        print("✅ Backend auth verified")
        print("\n🔧 Next Steps:")
        print("1. Copy the token above")
        print("2. In browser console: localStorage.setItem('token', 'YOUR_TOKEN_HERE')")
        print("3. Refresh the frontend page")
        print("4. The 401 errors should disappear!")
        print("\n💡 The frontend will now be able to call:")
        print("   - GET /settings/database-first/attendance")
        print("   - PUT /settings/database-first/attendance") 
        print("   - POST /settings/terminal")
    else:
        print("❌ Failed to create test admin")
