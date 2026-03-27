#!/usr/bin/env python3
"""
UNIGOM Biométrie - Correction colonnes manquantes SQLite
Script pour ajouter les colonnes manquantes à la table employees
"""

import sqlite3
import os
from datetime import datetime

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def fix_missing_columns():
    """Ajouter les colonnes manquantes à la table employees"""
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🔧 Correction des colonnes manquantes...")
    
    # Colonnes à ajouter
    columns_to_add = [
        ("is_active", "BOOLEAN DEFAULT 1"),
        ("created_at", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
        ("updated_at", "DATETIME DEFAULT CURRENT_TIMESTAMP")
    ]
    
    for column_name, column_def in columns_to_add:
        try:
            cursor.execute(f"ALTER TABLE employees ADD COLUMN {column_name} {column_def}")
            print(f"✅ Colonne '{column_name}' ajoutée")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"ℹ️  La colonne '{column_name}' existe déjà")
            else:
                print(f"❌ Erreur ajout colonne '{column_name}': {e}")
    
    # S'assurer que les colonnes existent dans rejected_logs aussi
    try:
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS rejected_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id VARCHAR(50),
            biometric_id VARCHAR(100),
            reason VARCHAR(200),
            details TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        print("✅ Table rejected_logs vérifiée/créée")
    except Exception as e:
        print(f"❌ Erreur table rejected_logs: {e}")
    
    # Valider les changements
    conn.commit()
    
    # Vérification
    print("\n🔍 Vérification de la structure...")
    cursor.execute("PRAGMA table_info(employees)")
    columns = cursor.fetchall()
    print(f"\n📋 Colonnes de la table employees ({len(columns)}):")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Structure de la base de données corrigée!")

if __name__ == "__main__":
    fix_missing_columns()
