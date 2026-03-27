#!/usr/bin/env python3
"""
Test script pour vérifier les endpoints dashboard avec authentification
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
        response = requests.post(url, headers=headers, json=data, timeout=10)
        if response.status_code == 200:
            return response.json()["access_token"]
        else:
            print(f"❌ Erreur login: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erreur connexion login: {e}")
        return None

def test_dashboard_endpoints():
    """Tester les endpoints dashboard"""
    
    token = get_token()
    if not token:
        print("❌ Impossible d'obtenir le token")
        return
    
    print(f"✅ Token obtenu: {token[:50]}...")
    
    # Tester les endpoints dashboard
    endpoints = [
        "/api/v1/dashboard/stats",
        "/api/v1/dashboard/attendance-today",
        "/api/v1/dashboard/real-time-status"
    ]
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    for endpoint in endpoints:
        try:
            url = f"http://localhost:8000{endpoint}"
            print(f"\n🚀 Test: {url}")
            
            response = requests.get(url, headers=headers, timeout=10)
            
            print(f"📥 Status: {response.status_code}")
            print(f"📥 Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                print("✅ Succès!")
                data = response.json()
                print(f"📄 Réponse: {json.dumps(data, indent=2)[:500]}...")
            else:
                print(f"❌ Erreur: {response.text}")
                
        except Exception as e:
            print(f"❌ Erreur requête: {e}")

if __name__ == "__main__":
    print("🚀 Test des endpoints dashboard...")
    test_dashboard_endpoints()
