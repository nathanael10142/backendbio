#!/usr/bin/env python3
"""
Script pour initialiser la base de données SQLite avec les tables et données nécessaires
"""

import sqlite3
import json
from datetime import datetime

def init_sqlite_database():
    """Initialiser la base de données SQLite avec les tables et données de base"""
    
    db_path = 'test_local_v2.db'
    
    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # =====================================================
    # 1. CRÉATION DES TABLES
    # =====================================================
    
    # Table system_settings
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            key_name TEXT NOT NULL,
            value TEXT NOT NULL,
            data_type TEXT DEFAULT 'string',
            description TEXT,
            is_encrypted BOOLEAN DEFAULT 0,
            is_readonly BOOLEAN DEFAULT 0,
            validation_rules TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_by TEXT DEFAULT 'system',
            UNIQUE(category, key_name)
        )
    ''')
    
    # Table biometric_terminals
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS biometric_terminals (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            location TEXT,
            ip TEXT,
            port INTEGER DEFAULT 80,
            ehome_port INTEGER DEFAULT 7660,
            ehome_server_ip TEXT,
            ehome_device_account TEXT,
            ehome_key TEXT,
            device_model TEXT,
            firmware_version TEXT,
            serial_number TEXT,
            status TEXT DEFAULT 'offline',
            enabled BOOLEAN DEFAULT 1,
            config TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_by TEXT DEFAULT 'system'
        )
    ''')
    
    # Table employees
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            biometric_id TEXT UNIQUE,
            position TEXT,
            is_active BOOLEAN DEFAULT 1,
            department TEXT,
            email TEXT,
            phone TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table attendances
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            biometric_id TEXT,
            device_id TEXT,
            check_time DATETIME NOT NULL,
            check_type TEXT NOT NULL,
            location TEXT,
            campus TEXT DEFAULT 'KINYUMBA',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            agent_uuid TEXT,
            date DATE,
            time_in TEXT,
            time_out TEXT,
            status TEXT DEFAULT 'present',
            FOREIGN KEY (employee_id) REFERENCES employees(id)
        )
    ''')
    
    # Table rejected_logs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rejected_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            biometric_id TEXT,
            device_id TEXT,
            reason TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            agent_uuid TEXT
        )
    ''')
    
    # Table agent_cache (pour le cache des agents)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agent_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_id TEXT UNIQUE,
            uuid TEXT UNIQUE,
            full_name TEXT,
            terminal_id TEXT,
            ip_address TEXT,
            is_active BOOLEAN DEFAULT 1,
            last_seen DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # =====================================================
    # 2. INSERTION DES DONNÉES DE BASE
    # =====================================================
    
    # Paramètres système
    system_settings = [
        ('system', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire UNIGOM (UTC+2)'),
        ('isup', 'port', '7660', 'int', 'Port d\'écoute ISUP pour terminaux biométriques'),
        ('isup', 'encryption_key', 'Unigom2026', 'string', 'Clé de chiffrement ISUP/EHome'),
        ('attendance', 'work_start_time', '06:00', 'string', 'Heure de début de travail'),
        ('attendance', 'entry_deadline', '08:00', 'string', 'Heure limite pour entrée sans retard'),
        ('attendance', 'grace_limit', '08:20', 'string', 'Délai de grâce pour retard'),
        ('attendance', 'work_end_time', '16:00', 'string', 'Heure de fin de travail'),
        ('attendance', 'allow_early_out', 'false', 'bool', 'Autoriser la sortie anticipée'),
        ('configuration', 'campus_id', 'KINYUMBA', 'string', 'ID du campus par défaut'),
        ('configuration', 'device_id', 'HIK001', 'string', 'ID de l\'appareil par défaut'),
        ('auth', 'jwt_expire_minutes', '1440', 'int', 'Durée session JWT en minutes')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO system_settings 
        (category, key_name, value, data_type, description) 
        VALUES (?, ?, ?, ?, ?)
    ''', system_settings)
    
    # Terminal biométrique
    terminal_config = {
        'timezone': 'Africa/Lubumbashi',
        'max_users': 5000,
        'template_format': 'ISO19794-2',
        'supports_face': True,
        'supports_fingerprint': True,
        'supports_card': True,
        'note': 'Terminal configuré en mode Database-First SQLite'
    }
    
    cursor.execute('''
        INSERT OR IGNORE INTO biometric_terminals 
        (id, name, location, ip, port, ehome_port, ehome_server_ip, 
         ehome_device_account, ehome_key, device_model, firmware_version, 
         serial_number, status, enabled, config) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        'HIK001', 'Terminal Principal UNIGOM', 'Campus de KINYUMBA', '95.216.18.174',
        80, 7660, 'api-presence.rhunigom.com', 'Unigom', 'Unigom2026',
        'DS-K1T804BEF', 'V2.3.4', 'DS-K1T804BEF2023UNIGOM001',
        'offline', 1, json.dumps(terminal_config)
    ))
    
    # Employés de test
    employees = [
        ('Admin UNIGOM', 'ADMIN001', 'Administrateur Système', 'IT', 'admin@unigom.com'),
        ('Agent Test 1', 'EMP001', 'Agent Sécurité', 'Sécurité', 'agent1@unigom.com'),
        ('Agent Test 2', 'EMP002', 'Agent Accueil', 'Accueil', 'agent2@unigom.com'),
        ('Nathan Admin', 'NATH001', 'Développeur', 'IT', 'nathan@unigom.com')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO employees 
        (name, biometric_id, position, department, email) 
        VALUES (?, ?, ?, ?, ?)
    ''', employees)
    
    # Peupler agent_cache
    cursor.execute('''
        INSERT OR IGNORE INTO agent_cache 
        (agent_id, uuid, full_name, terminal_id, is_active) 
        SELECT biometric_id, CAST(id AS TEXT), name, 'HIK001', is_active 
        FROM employees 
        WHERE is_active = 1
    ''')
    
    # Ajouter quelques données de test pour attendances
    from datetime import datetime, date
    today = date.today()
    
    attendances_test = [
        (1, 'ADMIN001', 'HIK001', datetime.now(), 'check_in', 'KINYUMBA', 'KINYUMBA', 'ADMIN001', today, '08:00', None, 'present'),
        (2, 'EMP001', 'HIK001', datetime.now(), 'check_in', 'KINYUMBA', 'KINYUMBA', 'EMP001', today, '07:45', None, 'present'),
        (3, 'NATH001', 'HIK001', datetime.now(), 'check_in', 'KINYUMBA', 'KINYUMBA', 'NATH001', today, '08:15', None, 'late'),
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO attendances 
        (employee_id, biometric_id, device_id, check_time, check_type, location, campus, agent_uuid, date, time_in, time_out, status) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', attendances_test)
    
    # Ajouter quelques rejected_logs
    rejected_logs_test = [
        ('UNKNOWN001', 'HIK001', 'Biometric ID not found', datetime.now(), 'UNKNOWN001'),
        ('INVALID002', 'HIK001', 'Device not authorized', datetime.now(), 'INVALID002'),
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO rejected_logs 
        (biometric_id, device_id, reason, timestamp, agent_uuid) 
        VALUES (?, ?, ?, ?, ?)
    ''', rejected_logs_test)
    
    # =====================================================
    # 3. VALIDATION
    # =====================================================
    
    conn.commit()
    
    # Vérification
    cursor.execute("SELECT COUNT(*) FROM system_settings")
    settings_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM biometric_terminals")
    terminals_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM employees")
    employees_count = cursor.fetchone()[0]
    
    print(f"🎉 Base de données SQLite initialisée avec succès!")
    print(f"📊 Paramètres système: {settings_count}")
    print(f"🖥️  Terminaux biométriques: {terminals_count}")
    print(f"👥 Employés: {employees_count}")
    print(f"📁 Fichier: {db_path}")
    
    conn.close()
    return True

if __name__ == "__main__":
    print("🚀 Initialisation de la base de données SQLite UNIGOM...")
    init_sqlite_database()
    print("\n✅ Prêt! Le serveur peut maintenant utiliser la base de données SQLite.")
