#!/usr/bin/env python3
"""
UNIGOM Biométrie - Initialisation SQLite Locale
Script pour créer et initialiser la base SQLite pour les tests locaux
"""

import sqlite3
import os
from datetime import datetime

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def create_database():
    """Créer la base de données SQLite avec les tables nécessaires"""
    
    # Supprimer l'ancienne base si elle existe
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"🗑️  Ancienne base {DB_PATH} supprimée")
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🗄️  Création de la base de données SQLite locale...")
    
    # =====================================================
    # TABLE SYSTEM_SETTINGS
    # =====================================================
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS system_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category VARCHAR(50) NOT NULL,
        key_name VARCHAR(100) NOT NULL,
        value TEXT,
        data_type VARCHAR(20) DEFAULT 'string',
        description TEXT,
        is_encrypted BOOLEAN DEFAULT 0,
        is_readonly BOOLEAN DEFAULT 0,
        validation_rules TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_by VARCHAR(100) DEFAULT 'setup_script',
        UNIQUE(category, key_name)
    )
    ''')
    
    # =====================================================
    # TABLE BIOMETRIC_TERMINALS
    # =====================================================
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS biometric_terminals (
        id VARCHAR(50) PRIMARY KEY,
        name VARCHAR(200) NOT NULL,
        location VARCHAR(200),
        ip VARCHAR(45),
        port INTEGER DEFAULT 80,
        ehome_port INTEGER DEFAULT 7660,
        ehome_server_ip VARCHAR(45),
        ehome_device_account VARCHAR(100),
        ehome_key VARCHAR(200),
        device_model VARCHAR(100),
        firmware_version VARCHAR(50),
        serial_number VARCHAR(100),
        status VARCHAR(20) DEFAULT 'offline',
        last_sync DATETIME,
        last_seen DATETIME,
        battery_level INTEGER,
        storage_used INTEGER,
        users_count INTEGER DEFAULT 0,
        enabled BOOLEAN DEFAULT 1,
        config TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_by VARCHAR(100) DEFAULT 'setup_script'
    )
    ''')
    
    # =====================================================
    # TABLE EMPLOYEES (pour les tests)
    # =====================================================
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uuid VARCHAR(36) UNIQUE,
        matricule VARCHAR(50) UNIQUE,
        name VARCHAR(200) NOT NULL,
        department VARCHAR(100),
        position VARCHAR(100),
        email VARCHAR(200),
        phone VARCHAR(50),
        biometric_id VARCHAR(100),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # =====================================================
    # TABLE ATTENDANCES
    # =====================================================
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        device_id VARCHAR(50),
        biometric_id VARCHAR(100),
        scan_time DATETIME,
        scan_type VARCHAR(20), -- 'entry', 'exit', 'break_start', 'break_end'
        status VARCHAR(20), -- 'present', 'late', 'early_exit', 'absent'
        work_date DATE,
        campus VARCHAR(50),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (employee_id) REFERENCES employees(id)
    )
    ''')
    
    # =====================================================
    # TABLE REJECTED_LOGS
    # =====================================================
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
    
    print("✅ Tables créées avec succès")
    
    # =====================================================
    # INSERTION DES DONNÉES DE CONFIGURATION
    # =====================================================
    
    print("📝 Insertion des données de configuration...")
    
    # Configuration ISUP
    settings_data = [
        ('isup', 'port', '7660', 'int', 'Port d\'écoute ISUP pour terminaux biométriques'),
        ('isup', 'encryption_key', 'Unigom2026', 'string', 'Clé de chiffrement ISUP/EHome'),
        ('hikvision', 'ip', '192.168.1.65', 'string', 'Adresse IP du terminal Hikvision local'),
        ('hikvision', 'user', 'admin', 'string', 'Utilisateur par défaut terminaux Hikvision'),
        ('hikvision', 'password', 'Unigom2026', 'string', 'Mot de passe par défaut terminaux Hikvision'),
        ('hikvision', 'timeout', '30', 'int', 'Délai de réponse max Hikvision en secondes'),
        ('attendance', 'work_start_time', '06:00', 'string', 'Heure de début de travail'),
        ('attendance', 'entry_deadline', '08:00', 'string', 'Heure limite pour entrée sans retard'),
        ('attendance', 'grace_limit', '08:20', 'string', 'Délai de grâce pour retard'),
        ('attendance', 'work_end_time', '16:00', 'string', 'Heure de fin de travail'),
        ('attendance', 'allow_early_out', 'false', 'bool', 'Autoriser sortie anticipée'),
        ('attendance', 'multi_campus_enabled', 'true', 'bool', 'Activer mode multi-campus'),
        ('attendance', 'default_campus', 'KINYUMBA', 'string', 'Campus par défaut'),
        ('system', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire UNIGOM'),
        ('system', 'sync_multi_campus', 'true', 'bool', 'Synchronisation multi-campus'),
        ('configuration', 'campus_id', 'KINYUMBA', 'string', 'ID du campus'),
        ('configuration', 'device_id', 'HIK001', 'string', 'ID de l\'appareil par défaut'),
        ('configuration', 'device_sends_local_time', 'true', 'bool', 'L\'appareil envoie l\'heure locale'),
        ('configuration', 'max_failed_attempts', '5', 'int', 'Nombre max de tentatives échouées'),
        ('configuration', 'lockout_minutes', '15', 'int', 'Durée de verrouillage en minutes'),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO system_settings 
    (category, key_name, value, data_type, description, updated_by)
    VALUES (?, ?, ?, ?, ?, 'setup_script')
    ''', settings_data)
    
    # Terminal HIK001
    cursor.execute('''
    INSERT OR IGNORE INTO biometric_terminals 
    (id, name, location, ip, port, ehome_port, ehome_server_ip, 
     ehome_device_account, ehome_key, device_model, firmware_version, 
     serial_number, status, enabled, config, updated_by)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        'HIK001',
        'Terminal Principal UNIGOM Local',
        'Campus de KINYUMBA (Local)',
        '192.168.1.65',
        80,
        7660,
        'localhost',
        'Unigom',
        'Unigom2026',
        'DS-K1T804BEF',
        'V2.3.4',
        'DS-K1T804BEF2023UNIGOM001',
        'offline',
        1,
        '{"timezone": "Africa/Lubumbashi", "campus": "KINYUMBA", "note": "Terminal local pour tests"}',
        'setup_script'
    ))
    
    # Employés de test
    employees_data = [
        (1, 'emp-001', 'MAT001', 'Jean Kabeya', 'Informatique', 'Développeur', 'jean.kabeya@unigom.edu', '0812345678', 'BI001'),
        (2, 'emp-002', 'MAT002', 'Marie Muteba', 'RH', 'Gestionnaire', 'marie.muteba@unigom.edu', '0823456789', 'BI002'),
        (3, 'emp-003', 'MAT003', 'Pierre Kalonji', 'Finance', 'Comptable', 'pierre.kalonji@unigom.edu', '0834567890', 'BI003'),
    ]
    
    cursor.executemany('''
    INSERT OR IGNORE INTO employees 
    (id, uuid, matricule, name, department, position, email, phone, biometric_id)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', employees_data)
    
    # Valider les changements
    conn.commit()
    
    print("✅ Données de configuration insérées avec succès")
    
    # =====================================================
    # VÉRIFICATION
    # =====================================================
    
    print("\n🔍 Vérification de la configuration...")
    
    # Vérifier system_settings
    cursor.execute("SELECT COUNT(*) FROM system_settings")
    settings_count = cursor.fetchone()[0]
    print(f"📊 Paramètres système: {settings_count}")
    
    # Vérifier biometric_terminals
    cursor.execute("SELECT COUNT(*) FROM biometric_terminals")
    terminals_count = cursor.fetchone()[0]
    print(f"🖥️  Terminaux biométriques: {terminals_count}")
    
    # Vérifier employees
    cursor.execute("SELECT COUNT(*) FROM employees")
    employees_count = cursor.fetchone()[0]
    print(f"👥 Employés de test: {employees_count}")
    
    # Afficher quelques paramètres clés
    print("\n📋 Paramètres clés:")
    cursor.execute('''
    SELECT category, key_name, value 
    FROM system_settings 
    WHERE category IN ('isup', 'attendance', 'system')
    ORDER BY category, key_name
    ''')
    
    for row in cursor.fetchall():
        print(f"  {row[0]}.{row[1]} = {row[2]}")
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Base de données SQLite '{DB_PATH}' initialisée avec succès!")
    print("🚀 Vous pouvez maintenant lancer l'application en mode local")

if __name__ == "__main__":
    create_database()
