#!/usr/bin/env python3
"""
UNIGOM Biométrie - Correction finale des tables SQLite
Script pour ajouter les colonnes et tables manquantes
"""

import sqlite3
import os
from datetime import datetime

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def fix_final_tables():
    """Ajouter les colonnes et tables manquantes pour le fonctionnement complet"""
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🔧 Correction finale des tables...")
    
    # 1. Ajouter la colonne createdAt à la table admins
    try:
        cursor.execute("ALTER TABLE admins ADD COLUMN createdAt DATETIME DEFAULT CURRENT_TIMESTAMP")
        print("✅ Colonne 'createdAt' ajoutée à la table admins")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("ℹ️  La colonne 'createdAt' existe déjà dans admins")
        else:
            print(f"❌ Erreur ajout colonne 'createdAt': {e}")
    
    # 2. Créer la table agent_cache
    try:
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS agent_cache (
            uuid VARCHAR(36) PRIMARY KEY,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        print("✅ Table 'agent_cache' créée")
    except Exception as e:
        print(f"❌ Erreur table agent_cache: {e}")
    
    # 3. Ajouter quelques données de test dans agent_cache
    cursor.execute('''
    INSERT OR IGNORE INTO agent_cache (uuid) VALUES 
    ('test-agent-001'),
    ('test-agent-002')
    ''')
    
    # 4. Vérifier la structure de la table admins
    print("\n🔍 Structure de la table admins:")
    cursor.execute("PRAGMA table_info(admins)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # 5. Vérifier les données de l'admin
    print("\n🔍 Vérification de l'admin:")
    cursor.execute("SELECT id, username, is_active, createdAt FROM admins WHERE username = 'nathanaelbatera'")
    admin = cursor.fetchone()
    if admin:
        print(f"✅ Admin trouvé: ID={admin[0]}, Username={admin[1]}, Actif={admin[2]}, Created={admin[3]}")
    else:
        print("❌ Admin non trouvé")
    
    # Valider les changements
    conn.commit()
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Corrections finales terminées!")

if __name__ == "__main__":
    fix_final_tables()
