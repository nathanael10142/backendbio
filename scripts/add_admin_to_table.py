#!/usr/bin/env python3
"""
UNIGOM Biométrie - Ajout Admin dans table Admin
Script pour ajouter l'admin dans la table Admin pour l'authentification
"""

import sqlite3
import os
from datetime import datetime
import hashlib

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def add_admin_to_admin_table():
    """Ajouter l'admin dans la table Admin pour l'authentification"""
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("👑 Ajout de l'admin dans la table Admin...")
    
    # Créer la table Admin si elle n'existe pas
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username VARCHAR(100) UNIQUE NOT NULL,
        hashed_password VARCHAR(255) NOT NULL,
        is_active BOOLEAN DEFAULT 1,
        failed_attempts INTEGER DEFAULT 0,
        locked_until DATETIME,
        last_login DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Ajouter l'admin nathanaelbatera
    password = "nathanael1209ba"
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    admin_data = (
        'nathanaelbatera',           # username
        password_hash,                  # password hash (SHA256)
        1,                              # is_active
        0,                              # failed_attempts
        None,                           # locked_until
        datetime.now(),                # last_login
    )
    
    cursor.execute('''
    INSERT OR REPLACE INTO Admin 
    (username, hashed_password, is_active, failed_attempts, locked_until, last_login)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', admin_data)
    
    print("✅ Admin ajouté dans la table Admin: nathanaelbatera / nathanael1209ba")
    
    # Valider les changements
    conn.commit()
    
    # Vérification
    print("\n🔍 Vérification de l'admin dans la table Admin...")
    cursor.execute("SELECT id, username, is_active, failed_attempts FROM Admin WHERE username = 'nathanaelbatera'")
    admin = cursor.fetchone()
    if admin:
        print(f"✅ Admin trouvé dans table Admin:")
        print(f"  ID: {admin[0]}")
        print(f"  Username: {admin[1]}")
        print(f"  Actif: {admin[2]}")
        print(f"  Tentatives échouées: {admin[3]}")
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Admin ajouté avec succès dans la table Admin!")
    print("🔐 Identifiants de connexion:")
    print("   Username: nathanaelbatera")
    print("   Password: nathanael1209ba")

if __name__ == "__main__":
    add_admin_to_admin_table()
