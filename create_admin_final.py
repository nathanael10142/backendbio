#!/usr/bin/env python3
"""
Script final pour créer l'admin UNIGOM
Version ultra-simplifiée sans dépendances
"""

import sys
import os

def main():
    print("🚀 CRÉATION ADMIN UNIGOM - MODE SIMPLE")
    print("=" * 50)
    
    # Identifiants
    username = "nathanaelbatera"
    password = "nathanael1209ba"
    email = "nathanaelbatera@gmail.com"
    
    print(f"📋 Username: {username}")
    print(f"📧 Password: {password}")
    print(f"📧 Email: {email}")
    print("-" * 50)
    
    # Instructions pour créer l'admin
    print("🔧 INSTRUCTIONS POUR CRÉER L'ADMIN:")
    print()
    print("1. VIA BASE DE DONNÉES:")
    print("   - Connecte-toi à ta base MySQL/MariaDB")
    print("   - Utilise ces commandes SQL:")
    print()
    
    # SQL pour MySQL/MariaDB
    sql_mysql = f"""-- Créer l'administrateur UNIGOM
INSERT INTO admins (username, hashed_password, is_active, failed_attempts, created_at) 
VALUES (
    '{username}', 
    SHA2('{password}'), 
    TRUE, 
    0, 
    NOW()
)
ON DUPLICATE KEY UPDATE 
    hashed_password = VALUES(hashed_password),
    is_active = VALUES(is_active),
    failed_attempts = VALUES(failed_attempts);"""
    
    print(sql_mysql)
    print("-" * 50)
    
    print("2. VIA API FASTAPI:")
    print("   - Assure-toi que le backend tourne sur localhost:8000")
    print("   - Utilise cette requête:")
    print()
    
    api_request = f"""curl -X POST "http://localhost:8000/auth/create-admin" \\
  -H "Content-Type: application/json" \\
  -d '{{"username": "{username}", "password": "{password}"}}'"""
    
    print(api_request)
    print("-" * 50)
    
    print("3. VIA DOCKER:")
    print("   - Si le backend tourne dans Docker:")
    print(f"   docker exec -it <container_name> python -c \"")
    print(f"   from app.models.presence import Admin; from app.api.auth import auth_service; ")
    print(f"   admin = Admin(username='{username}', hashed_password=auth_service.get_password_hash('{password}'), is_active=True); ")
    print(f"   db.add(admin); db.commit(); print('Admin créé!')\"")
    print()
    
    print("🌐 URLS DE CONNEXION:")
    print("   Frontend: http://localhost:3000/auth/sign-in")
    print("   Backend API: http://localhost:8000/docs")
    print("   Health Check: http://localhost:8000/health")
    print()
    
    print("✅ Script terminé! Utilise une des méthodes ci-dessus.")

if __name__ == "__main__":
    main()
