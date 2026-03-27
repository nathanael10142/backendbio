#!/usr/bin/env python3
"""
Script direct pour créer un admin sans dépendances externes
"""

import sqlite3
import hashlib
import os

def hash_password(password: str) -> str:
    """Hash un mot de passe avec SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_admin_sqlite():
    """Créer un admin dans la base SQLite si utilisée"""
    
    # Configuration
    username = "nathanaelbatera"
    password = "nathanael1209ba"
    email = "nathanaelbatera@gmail.com"
    
    print("🚀 Création de l'administrateur UNIGOM")
    print("=" * 50)
    
    # Chercher les fichiers de base de données possibles
    db_paths = [
        "presence.db",
        "app/presence.db", 
        "data/presence.db",
        "database/presence.db"
    ]
    
    db_file = None
    for path in db_paths:
        if os.path.exists(path):
            db_file = path
            break
    
    if not db_file:
        print("❌ Aucune base de données SQLite trouvée")
        print("\n📋 Essayez avec MySQL/MariaDB en utilisant:")
        print("   Username: nathanaelbatera")
        print("   Password: nathanael1209ba")
        print("   Hash: " + hash_password(password))
        return False
    
    print(f"✅ Base de données trouvée: {db_file}")
    
    try:
        # Connexion à la base
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        # Créer la table admins si elle n'existe pas
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) NOT NULL UNIQUE,
            hashed_password VARCHAR(255) NOT NULL,
            is_active BOOLEAN NOT NULL DEFAULT TRUE,
            failed_attempts INTEGER NOT NULL DEFAULT 0,
            locked_until DATETIME NULL,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            last_login DATETIME NULL
        )
        ''')
        
        # Vérifier si l'admin existe
        cursor.execute("SELECT id FROM admins WHERE username = ?", (username,))
        existing = cursor.fetchone()
        
        if existing:
            print(f"⚠️  L'admin '{username}' existe déjà (ID: {existing[0]})")
            # Mettre à jour le mot de passe
            hashed = hash_password(password)
            cursor.execute(
                "UPDATE admins SET hashed_password = ?, is_active = TRUE WHERE username = ?",
                (hashed, username)
            )
            print("✅ Mot de passe mis à jour!")
        else:
            # Créer le nouvel admin
            hashed = hash_password(password)
            cursor.execute('''
            INSERT INTO admins (username, hashed_password, is_active, failed_attempts, created_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (username, hashed, True, 0))
            
            print("✅ Admin créé avec succès!")
        
        # Sauvegarder
        conn.commit()
        
        # Vérifier
        cursor.execute("SELECT id, username, is_active, created_at FROM admins WHERE username = ?", (username,))
        admin = cursor.fetchone()
        
        if admin:
            print(f"\n📋 Détails de l'admin:")
            print(f"   ID: {admin[0]}")
            print(f"   Username: {admin[1]}")
            print(f"   Actif: {admin[2]}")
            print(f"   Créé le: {admin[3]}")
        
        print(f"\n🔐 Identifiants de connexion:")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Email: {email}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

if __name__ == "__main__":
    create_admin_sqlite()
