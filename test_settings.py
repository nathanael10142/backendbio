#!/usr/bin/env python3
"""
Test script pour vérifier l'endpoint settings avec le nouveau design uniforme
"""

import requests
import json

def get_token():
    """Obtenir un token JWT"""
    
    url = "http://localhost:8000/api/v1/auth/login"
    headers = {"Content-Type": "application/json"}
    data = {
        "username": "admin",
        "password": "admin"
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        if response.status_code == 200:
            return response.json()["access_token"]
        else:
            print(f"❌ Erreur login: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur connexion login: {e}")
        return None

def test_settings_endpoints():
    """Tester les endpoints settings avec le nouveau design uniforme"""
    
    token = get_token()
    if not token:
        print("❌ Impossible d'obtenir le token")
        return
    
    print(f"✅ Token obtenu: {token[:50]}...")
    
    # Tester les endpoints settings
    endpoints = [
        "/api/v1/settings/database-first",
        "/api/v1/settings"
    ]
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    for endpoint in endpoints:
        try:
            url = f"http://localhost:8000{endpoint}"
            print(f"\n🚀 Test: {url}")
            
            response = requests.get(url, headers=headers, timeout=30)
            
            print(f"📥 Status: {response.status_code}")
            print(f"📥 Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                print("✅ Succès!")
                data = response.json()
                if endpoint == "/api/v1/settings/database-first":
                    print(f"📄 Total settings: {data.get('total_settings', 0)}")
                    print(f"📄 Total terminals: {data.get('total_terminals', 0)}")
                    print(f"📄 Categories: {list(data.get('categories', {}).keys())}")
                else:
                    print(f"📄 Settings keys: {list(data.get('settings', {}).keys())}")
            else:
                print(f"❌ Erreur: {response.text}")
                
        except Exception as e:
            print(f"❌ Erreur requête: {e}")

if __name__ == "__main__":
    print("🚀 Test des endpoints settings (design uniforme)...")
    test_settings_endpoints()
