#!/usr/bin/env python3
"""
UNIGOM Biométrie - Correction nom de table Admin
Script pour renommer la table Admin en admins ou créer une vue
"""

import sqlite3
import os
from datetime import datetime

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def fix_admin_table_name():
    """Corriger le nom de la table Admin en admins"""
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🔧 Correction du nom de la table Admin...")
    
    # Créer la table admins avec la même structure que Admin
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS admins (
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
    
    # Copier les données de Admin vers admins
    cursor.execute('''
    INSERT OR REPLACE INTO admins 
    (id, username, hashed_password, is_active, failed_attempts, locked_until, last_login, created_at)
    SELECT id, username, hashed_password, is_active, failed_attempts, locked_until, last_login, created_at 
    FROM Admin
    ''')
    
    # Vérification
    cursor.execute("SELECT COUNT(*) FROM admins")
    admin_count = cursor.fetchone()[0]
    print(f"✅ Table 'admins' créée avec {admin_count} administrateur(s)")
    
    # Valider les changements
    conn.commit()
    
    # Vérification
    print("\n🔍 Vérification de la table admins...")
    cursor.execute("SELECT id, username, is_active FROM admins WHERE username = 'nathanaelbatera'")
    admin = cursor.fetchone()
    if admin:
        print(f"✅ Admin trouvé dans table admins:")
        print(f"  ID: {admin[0]}")
        print(f"  Username: {admin[1]}")
        print(f"  Actif: {admin[2]}")
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Correction de la table admin terminée!")

if __name__ == "__main__":
    fix_admin_table_name()
