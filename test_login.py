#!/usr/bin/env python3
"""
Test script pour vérifier l'API login
"""

import requests
import json

def test_login():
    """Tester l'endpoint login"""
    
    url = "http://localhost:8000/api/v1/auth/login"
    headers = {"Content-Type": "application/json"}
    data = {
        "username": "admin",
        "password": "admin"
    }
    
    try:
        print(f"🚀 Test de connexion vers: {url}")
        print(f"📤 Données envoyées: {json.dumps(data, indent=2)}")
        
        response = requests.post(url, headers=headers, json=data, timeout=10)
        
        print(f"📥 Status Code: {response.status_code}")
        print(f"📥 Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            print("✅ Connexion réussie!")
            print(f"📄 Réponse: {json.dumps(response.json(), indent=2)}")
        else:
            print("❌ Erreur de connexion")
            print(f"📄 Réponse: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Erreur de connexion - Le serveur est-il démarré?")
    except requests.exceptions.Timeout:
        print("❌ Timeout - Le serveur met trop longtemps à répondre")
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")

if __name__ == "__main__":
    test_login()
