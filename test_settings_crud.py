#!/usr/bin/env python3
"""
Test script pour vérifier les endpoints CRUD des settings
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

def test_settings_crud():
    """Tester les endpoints CRUD des settings"""
    
    token = get_token()
    if not token:
        print("❌ Impossible d'obtenir le token")
        return
    
    print(f"✅ Token obtenu: {token[:50]}...")
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    # 1. Test CREATE
    print("\n🚀 Test CREATE nouveau paramètre")
    create_data = {
        "category": "test",
        "key_name": "test_param",
        "value": "test_value",
        "data_type": "string",
        "description": "Paramètre de test"
    }
    
    try:
        response = requests.post("http://localhost:8000/api/v1/settings/database-first", 
                               headers=headers, json=create_data, timeout=30)
        print(f"📥 Status CREATE: {response.status_code}")
        if response.status_code == 200:
            print("✅ CREATE réussi!")
            print(f"📄 Réponse: {response.json()}")
        else:
            print(f"❌ Erreur CREATE: {response.text}")
    except Exception as e:
        print(f"❌ Erreur CREATE: {e}")
    
    # 2. Test UPDATE
    print("\n🚀 Test UPDATE paramètre")
    update_data = {
        "category": "test",
        "key_name": "test_param",
        "value": "test_value_updated"
    }
    
    try:
        response = requests.put("http://localhost:8000/api/v1/settings/database-first", 
                              headers=headers, json=update_data, timeout=30)
        print(f"📥 Status UPDATE: {response.status_code}")
        if response.status_code == 200:
            print("✅ UPDATE réussi!")
            print(f"📄 Réponse: {response.json()}")
        else:
            print(f"❌ Erreur UPDATE: {response.text}")
    except Exception as e:
        print(f"❌ Erreur UPDATE: {e}")
    
    # 3. Test READ après UPDATE
    print("\n🚀 Test READ après mise à jour")
    try:
        response = requests.get("http://localhost:8000/api/v1/settings/database-first?category=test", 
                              headers=headers, timeout=30)
        print(f"📥 Status READ: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("✅ READ réussi!")
            print(f"📄 Paramètres trouvés: {len(data['settings'])}")
            for setting in data['settings']:
                print(f"  - {setting['category']}.{setting['key_name']} = {setting['value']}")
        else:
            print(f"❌ Erreur READ: {response.text}")
    except Exception as e:
        print(f"❌ Erreur READ: {e}")
    
    # 4. Test DELETE
    print("\n🚀 Test DELETE paramètre")
    try:
        response = requests.delete("http://localhost:8000/api/v1/settings/database-first?category=test&key_name=test_param", 
                                 headers=headers, timeout=30)
        print(f"📥 Status DELETE: {response.status_code}")
        if response.status_code == 200:
            print("✅ DELETE réussi!")
            print(f"📄 Réponse: {response.json()}")
        else:
            print(f"❌ Erreur DELETE: {response.text}")
    except Exception as e:
        print(f"❌ Erreur DELETE: {e}")
    
    # 5. Test VALIDATE
    print("\n🚀 Test VALIDATE paramètres")
    try:
        response = requests.get("http://localhost:8000/api/v1/settings/validate", 
                              headers=headers, timeout=30)
        print(f"📥 Status VALIDATE: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("✅ VALIDATE réussi!")
            print(f"📄 Valid overall: {data['overall_valid']}")
            for validation_name, validation in data['validations'].items():
                print(f"  - {validation_name}: {validation['valid']} - {validation['message']}")
        else:
            print(f"❌ Erreur VALIDATE: {response.text}")
    except Exception as e:
        print(f"❌ Erreur VALIDATE: {e}")
    
    # 6. Test REFRESH CACHE
    print("\n🚀 Test REFRESH CACHE")
    try:
        response = requests.post("http://localhost:8000/api/v1/settings/refresh-cache", 
                               headers=headers, timeout=30)
        print(f"📥 Status REFRESH: {response.status_code}")
        if response.status_code == 200:
            print("✅ REFRESH réussi!")
            print(f"📄 Réponse: {response.json()}")
        else:
            print(f"❌ Erreur REFRESH: {response.text}")
    except Exception as e:
        print(f"❌ Erreur REFRESH: {e}")

if __name__ == "__main__":
    print("🚀 Test CRUD des settings (backend corrigé)...")
    test_settings_crud()
