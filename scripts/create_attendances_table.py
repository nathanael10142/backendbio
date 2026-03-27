#!/usr/bin/env python3
"""
UNIGOM Biométrie - Création table attendances complète
Script pour créer la table attendances avec toutes les colonnes nécessaires
"""

import sqlite3
import os
from datetime import datetime

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def create_attendances_table():
    """Créer la table attendances avec toutes les colonnes nécessaires"""
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🔧 Création de la table attendances...")
    
    # Supprimer l'ancienne table si elle existe
    cursor.execute("DROP TABLE IF EXISTS attendances")
    
    # Créer la table attendances complète
    cursor.execute('''
    CREATE TABLE attendances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent_uuid VARCHAR(36),
        date DATE,
        time_in TIME,
        time_out TIME,
        status VARCHAR(50),
        work_duration INTEGER,
        late_duration INTEGER,
        notes TEXT,
        device_id VARCHAR(50),
        verification_method VARCHAR(50),
        sync_status VARCHAR(20),
        timezone VARCHAR(50),
        timestamp_kinyumba DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Ajouter quelques données de test
    test_attendances = [
        ('test-agent-001', '2026-03-17', '08:00:00', '17:00:00', 'present', 540, 0, 'Normal', 'HIK001', 'fingerprint', 'synced', 'Africa/Lubumbashi', datetime.now()),
        ('test-agent-002', '2026-03-17', '08:15:00', '17:30:00', 'late', 525, 15, 'Retard 15min', 'HIK001', 'fingerprint', 'synced', 'Africa/Lubumbashi', datetime.now()),
        ('test-agent-003', '2026-03-17', '07:45:00', None, 'early_checkin', 0, 0, 'Arrivée anticipée', 'HIK001', 'fingerprint', 'synced', 'Africa/Lubumbashi', datetime.now()),
    ]
    
    cursor.executemany('''
    INSERT INTO attendances 
    (agent_uuid, date, time_in, time_out, status, work_duration, late_duration, notes, device_id, verification_method, sync_status, timezone, timestamp_kinyumba)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', test_attendances)
    
    print("✅ Table attendances créée avec 3 enregistrements de test")
    
    # Vérification
    print("\n🔍 Structure de la table attendances:")
    cursor.execute("PRAGMA table_info(attendances)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # Vérification des données
    print("\n🔍 Données de test:")
    cursor.execute("SELECT id, agent_uuid, date, time_in, status FROM attendances LIMIT 3")
    rows = cursor.fetchall()
    for row in rows:
        print(f"  ID: {row[0]}, Agent: {row[1]}, Date: {row[2]}, Time: {row[3]}, Status: {row[4]}")
    
    # Valider les changements
    conn.commit()
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Table attendances créée avec succès!")

if __name__ == "__main__":
    create_attendances_table()
