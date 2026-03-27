#!/usr/bin/env python3
"""
Test script pour vérifier l'endpoint employees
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

def test_employees_endpoint():
    """Tester l'endpoint employees"""
    
    token = get_token()
    if not token:
        print("❌ Impossible d'obtenir le token")
        return
    
    print(f"✅ Token obtenu: {token[:50]}...")
    
    # Tester l'endpoint employees
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    try:
        url = "http://localhost:8000/api/v1/employees"
        print(f"\n🚀 Test: {url}")
        
        response = requests.get(url, headers=headers, timeout=10)
        
        print(f"📥 Status: {response.status_code}")
        print(f"📥 Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            print("✅ Succès!")
            data = response.json()
            print(f"📄 Nombre d'employés: {len(data)}")
            if data:
                print(f"📄 Premier employé: {json.dumps(data[0], indent=2)}")
        else:
            print(f"❌ Erreur: {response.text}")
            
    except Exception as e:
        print(f"❌ Erreur requête: {e}")

if __name__ == "__main__":
    print("🚀 Test de l'endpoint employees...")
    test_employees_endpoint()
