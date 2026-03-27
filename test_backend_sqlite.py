#!/usr/bin/env python3
"""
Script pour tester l'authentification avec la base SQLite locale
"""

import requests
import json

def test_authentication():
    """Test l'authentification des administrateurs"""
    
    base_url = "http://localhost:8000"
    
    # Comptes à tester
    admin_accounts = [
        {"username": "admin", "password": "admin123"},
        {"username": "superviseur", "password": "super123"},
        {"username": "rh_manager", "password": "rh2024"},
        {"username": "tech_admin", "password": "tech2024"},
        {"username": "audit_user", "password": "audit2024"}
    ]
    
    print("🔐 Test d'authentification des administrateurs")
    print("=" * 50)
    
    for account in admin_accounts:
        username = account["username"]
        password = account["password"]
        
        try:
            # Test de login
            login_data = {
                "username": username,
                "password": password
            }
            
            response = requests.post(
                f"{base_url}/api/v1/auth/login",
                json=login_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                access_token = result.get("access_token")
                user_info = result.get("user", {})
                
                print(f"✅ {username}: Connexion réussie")
                print(f"   Token: {access_token[:20]}..." if access_token else "   Token: Non reçu")
                print(f"   User: {user_info.get('username', 'N/A')}")
                
                # Test de récupération des employés
                if access_token:
                    headers = {"Authorization": f"Bearer {access_token}"}
                    emp_response = requests.get(
                        f"{base_url}/api/v1/employees/",
                        headers=headers,
                        timeout=10
                    )
                    
                    if emp_response.status_code == 200:
                        employees = emp_response.json()
                        if isinstance(employees, list):
                            print(f"   Employés: {len(employees)} trouvés")
                        else:
                            print(f"   Employés: Données reçues")
                    else:
                        print(f"   Employés: Erreur {emp_response.status_code}")
                
            else:
                print(f"❌ {username}: Échec connexion ({response.status_code})")
                if response.text:
                    try:
                        error_info = response.json()
                        print(f"   Erreur: {error_info.get('detail', 'Inconnue')}")
                    except:
                        print(f"   Erreur: {response.text[:100]}...")
                        
        except requests.exceptions.ConnectionError:
            print(f"❌ {username}: Serveur inaccessible")
            print("   💡 Assurez-vous que le backend tourne sur localhost:8000")
            break
        except Exception as e:
            print(f"❌ {username}: Erreur {str(e)}")
        
        print()

def test_database_connection():
    """Test la connexion à la base de données via l'API"""
    
    base_url = "http://localhost:8000"
    
    print("🗄️ Test de connexion à la base de données")
    print("=" * 50)
    
    try:
        # Test du endpoint health
        response = requests.get(f"{base_url}/health", timeout=10)
        
        if response.status_code == 200:
            health_info = response.json()
            print(f"✅ Health check: {health_info}")
            
            # Test avec authentification admin
            login_data = {"username": "admin", "password": "admin123"}
            auth_response = requests.post(
                f"{base_url}/api/v1/auth/login",
                json=login_data,
                timeout=10
            )
            
            if auth_response.status_code == 200:
                token = auth_response.json().get("access_token")
                headers = {"Authorization": f"Bearer {token}"}
                
                # Test des terminaux
                terminals_response = requests.get(
                    f"{base_url}/api/v1/settings/terminals",
                    headers=headers,
                    timeout=10
                )
                
                if terminals_response.status_code == 200:
                    terminals = terminals_response.json()
                    print(f"✅ Terminaux: {len(terminals) if isinstance(terminals, list) else 'Données reçues'}")
                else:
                    print(f"❌ Terminaux: Erreur {terminals_response.status_code}")
                
                # Test des pointages
                attendances_response = requests.get(
                    f"{base_url}/api/v1/scans/",
                    headers=headers,
                    timeout=10
                )
                
                if attendances_response.status_code == 200:
                    attendances = attendances_response.json()
                    print(f"✅ Pointages: {len(attendances) if isinstance(attendances, list) else 'Données reçues'}")
                else:
                    print(f"❌ Pointages: Erreur {attendances_response.status_code}")
                    
        else:
            print(f"❌ Health check: Erreur {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Serveur inaccessible")
        print("   💡 Démarrez le backend avec: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")

if __name__ == "__main__":
    print("🚀 Test du backend UNIGOM avec base SQLite locale")
    print("=" * 60)
    print()
    
    # Test de connexion à la base de données
    test_database_connection()
    print()
    
    # Test d'authentification
    test_authentication()
    
    print("\n📝 Notes:")
    print("• Assurez-vous d'utiliser .env.local comme fichier de configuration")
    print("• Le backend doit être démarré avec: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload")
    print("• La base de données unigom_biometric_test.db doit être dans le répertoire backend")
