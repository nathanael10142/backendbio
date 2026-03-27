#!/usr/bin/env python3
"""
Script pour créer un admin via l'API FastAPI
"""

import requests
import hashlib

def hash_password(password: str) -> str:
    """Hash un mot de passe avec SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_admin_via_api():
    """Créer un admin via l'API"""
    
    # Configuration
    api_url = "http://localhost:8000"
    email = "nathanaelbatera@gmail.com"
    password = "nathanael1209ba"
    username = email.split('@')[0]
    
    print(f"🚀 Création de l'administrateur via API")
    print(f"   URL: {api_url}")
    print(f"   Username: {username}")
    print("-" * 50)
    
    try:
        # Vérifier si l'API est accessible
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code != 200:
            print("❌ L'API n'est pas accessible!")
            return False
            
        print("✅ API accessible!")
        
        # Pour l'instant, afficher les infos pour création manuelle
        hashed_password = hash_password(password)
        
        print("\n📋 Informations pour créer l'admin:")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Hashed: {hashed_password}")
        
        print("\n💡 Options pour créer l'admin:")
        print("1. Via phpMyAdmin/MySQL Workbench avec le SQL du script précédent")
        print("2. Via l'interface d'administration si elle existe")
        print("3. Directement dans la base de données")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur de connexion à l'API: {e}")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    create_admin_via_api()
