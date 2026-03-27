#!/usr/bin/env python3
"""
UNIGOM Biométrie - Correction finale des tables
Script pour corriger les problèmes de format et ajouter les colonnes manquantes
"""

import sqlite3
import os
from datetime import datetime

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def fix_final_issues():
    """Corriger les problèmes de format et colonnes manquantes"""
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🔧 Correction finale des problèmes...")
    
    # 1. Corriger la table attendances - convertir TIME en TEXT pour éviter l'erreur datetime
    cursor.execute("DROP TABLE IF EXISTS attendances")
    
    cursor.execute('''
    CREATE TABLE attendances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent_uuid VARCHAR(36),
        date DATE,
        time_in TEXT,  -- Changé de TIME à TEXT
        time_out TEXT, -- Changé de TIME à TEXT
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
    
    # Ajouter des données de test avec des formats TEXT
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
    
    print("✅ Table attendances recréée avec format TEXT pour time_in/time_out")
    
    # 2. Corriger la table rejected_logs avec la colonne timestamp
    cursor.execute("DROP TABLE IF EXISTS rejected_logs")
    
    cursor.execute('''
    CREATE TABLE rejected_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id VARCHAR(50),
        biometric_id VARCHAR(100),
        reason VARCHAR(200),
        details TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP  -- Ajout de la colonne timestamp
    )
    ''')
    
    # Ajouter quelques données de test
    test_rejections = [
        ('HIK001', '00000010', 'employee_not_found', 'Biometric ID non trouvé dans la base', datetime.now()),
        ('HIK001', '00000011', 'device_disabled', 'Terminal désactivé', datetime.now()),
    ]
    
    cursor.executemany('''
    INSERT INTO rejected_logs 
    (device_id, biometric_id, reason, details, timestamp)
    VALUES (?, ?, ?, ?, ?)
    ''', test_rejections)
    
    print("✅ Table rejected_logs créée avec colonne timestamp")
    
    # Vérification
    print("\n🔍 Vérification des tables:")
    
    print("\n📋 attendances (3 enregistrements):")
    cursor.execute("SELECT id, agent_uuid, date, time_in, status FROM attendances LIMIT 3")
    rows = cursor.fetchall()
    for row in rows:
        print(f"  ID: {row[0]}, Agent: {row[1]}, Date: {row[2]}, Time: {row[3]}, Status: {row[4]}")
    
    print("\n📋 rejected_logs (2 enregistrements):")
    cursor.execute("SELECT id, device_id, biometric_id, reason, timestamp FROM rejected_logs LIMIT 2")
    rows = cursor.fetchall()
    for row in rows:
        print(f"  ID: {row[0]}, Device: {row[1]}, BioID: {row[2]}, Reason: {row[3]}, Time: {row[4]}")
    
    # Valider les changements
    conn.commit()
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Corrections finales terminées!")

if __name__ == "__main__":
    fix_final_issues()
