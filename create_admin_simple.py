#!/usr/bin/env python3
"""
Script simplifié pour créer un administrateur UNIGOM
Version sans dépendances complexes
"""

import hashlib
import sys
import os

def hash_password(password: str) -> str:
    """Hash un mot de passe avec SHA-256 (temporaire)"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_admin_sql():
    """Génère le SQL pour créer un administrateur"""
    
    # Email et mot de passe
    email = "nathanaelbatera@gmail.com"
    password = "nathanael1209ba"
    
    # Extraire le username de l'email
    username = email.split('@')[0]
    
    # Hasher le mot de passe
    hashed_password = hash_password(password)
    
    print(f"🔧 Création de l'administrateur : {username}")
    print(f"📧 Email : {email}")
    print("-" * 60)
    
    # Générer le SQL
    sql_commands = f"""
-- Créer l'administrateur UNIGOM
INSERT INTO admins (username, hashed_password, is_active, failed_attempts, created_at) 
VALUES (
    '{username}', 
    '{hashed_password}', 
    TRUE, 
    0, 
    NOW()
)
ON DUPLICATE KEY UPDATE 
    hashed_password = VALUES(hashed_password),
    is_active = VALUES(is_active),
    failed_attempts = VALUES(failed_attempts);

-- Vérifier la création
SELECT * FROM admins WHERE username = '{username}';
"""
    
    print("📋 Commandes SQL à exécuter:")
    print("=" * 60)
    print(sql_commands)
    print("=" * 60)
    
    print("\n🔐 Identifiants de connexion:")
    print(f"   Username: {username}")
    print(f"   Password: {password}")
    print(f"   Email: {email}")
    print()
    print("🌐 URL de connexion: http://localhost:3000/auth/sign-in")
    print()
    print("💡 Pour exécuter ces commandes:")
    print("   1. Connecte-toi à MySQL/MariaDB")
    print("   2. Sélectionne la base de données 'presence'")
    print("   3. Copie-colle les commandes SQL ci-dessus")
    
    return sql_commands

def create_direct_insert():
    """Version pour insertion directe si on a accès à la base"""
    
    email = "nathanaelbatera@gmail.com"
    password = "nathanael1209ba"
    username = email.split('@')[0]
    hashed_password = hash_password(password)
    
    print(f"\n🎯 Si tu as accès direct à la base de données:")
    print(f"   Username: {username}")
    print(f"   Hashed Password: {hashed_password}")
    print(f"   Email: {email}")
    
    return {
        'username': username,
        'hashed_password': hashed_password,
        'email': email,
        'password': password
    }

if __name__ == "__main__":
    print("🚀 Création de l'administrateur UNIGOM")
    print("=" * 60)
    
    # Générer le SQL
    create_admin_sql()
    
    # Infos pour insertion directe
    create_direct_insert()
    
    print("\n✅ Script terminé! Utilise les commandes SQL ci-dessus.")
