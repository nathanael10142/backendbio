#!/usr/bin/env python3
"""
Script pour créer un admin dans la base de données SQLite
"""

import sqlite3
import hashlib
from datetime import datetime

def create_admin():
    """Créer un admin par défaut"""
    
    db_path = 'test_local_v2.db'
    
    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Créer la table admins si elle n'existe pas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            failed_attempts INTEGER DEFAULT 0,
            locked_until DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_login DATETIME
        )
    ''')
    
    # Ajouter la colonne locked_until si elle n'existe pas
    try:
        cursor.execute("ALTER TABLE admins ADD COLUMN locked_until DATETIME")
        print("✅ Colonne locked_until ajoutée")
    except sqlite3.OperationalError:
        print("ℹ️ Colonne locked_until existe déjà")
    
    # Hash du mot de passe "admin"
    password = "admin"
    # Utiliser un hash simple pour le test (en production, utiliser bcrypt)
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    # Insérer l'admin
    try:
        cursor.execute('''
            INSERT OR IGNORE INTO admins (username, hashed_password, is_active)
            VALUES (?, ?, ?)
        ''', ("admin", hashed_password, 1))
        
        conn.commit()
        
        # Vérifier
        cursor.execute("SELECT id, username, is_active FROM admins WHERE username = ?", ("admin",))
        admin = cursor.fetchone()
        
        if admin:
            print(f"✅ Admin créé avec succès!")
            print(f"📋 ID: {admin[0]}")
            print(f"👤 Username: {admin[1]}")
            print(f"🟢 Active: {bool(admin[2])}")
            print(f"🔑 Password: {password}")
            print(f"🔐 Hash: {hashed_password}")
        else:
            print("❌ Erreur lors de la création de l'admin")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("🚀 Création de l'admin par défaut...")
    create_admin()
    print("\n🎯 Vous pouvez maintenant vous connecter avec:")
    print("   Username: admin")
    print("   Password: admin")
