#!/usr/bin/env python3
"""
Initialisation COMPLÈTE de la base de données SQLite pour UNIGOM Biométrie
Crée TOUTES les tables requises selon les modèles SQLAlchemy exacts
"""

import sqlite3
import hashlib
import os
from datetime import datetime, timedelta
import random

# Créer des références locales pour éviter les conflits
now = datetime.now

def create_complete_database():
    """Créer la base de données SQLite avec TOUTES les tables nécessaires"""
    
    # Nom de la base de données
    db_path = "test_local.db"
    
    # Supprimer l'ancienne base si elle existe
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"✅ Ancienne base de données {db_path} supprimée")
    
    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("🚀 Création de la base de données SQLite COMPLÈTE...")
    print("=" * 60)
    
    # ========================================
    # TABLES PRINCIPALES (BasePresence)
    # ========================================
    
    # Table admins
    cursor.execute('''
        CREATE TABLE admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) NOT NULL UNIQUE,
            hashed_password VARCHAR(255) NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            failed_attempts INTEGER DEFAULT 0,
            locked_until TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    print("✅ Table 'admins' créée")
    
    # Table employees (modèle presence.py)
    cursor.execute('''
        CREATE TABLE employees (
            id TEXT PRIMARY KEY,
            matricule TEXT NOT NULL,
            nom TEXT NOT NULL,
            postnom TEXT,
            prenom TEXT,
            sexe TEXT NOT NULL,
            dateNaissance TEXT NOT NULL,
            lieuNaissance TEXT NOT NULL,
            nationalite TEXT DEFAULT 'Congolaise',
            provinceOrigine TEXT NOT NULL,
            villeResidence TEXT NOT NULL,
            adresseComplete TEXT NOT NULL,
            telephone TEXT,
            email TEXT NOT NULL,
            etatCivil TEXT,
            photo TEXT,
            statut TEXT DEFAULT 'actif',
            posteId INTEGER NOT NULL,
            gradeId INTEGER NOT NULL,
            categorieId INTEGER NOT NULL,
            affectationId INTEGER NOT NULL,
            chefId TEXT,
            situationAdministrative TEXT DEFAULT 'permanent',
            typeAgent TEXT DEFAULT 'temps plein',
            dateEmbauche TEXT,
            numCnas TEXT,
            numeroActeEngagement TEXT NOT NULL,
            situationFamiliale INTEGER DEFAULT 0,
            domaineEtude TEXT NOT NULL,
            domaineRecherche TEXT NOT NULL,
            isConfirmed TEXT DEFAULT 'en attente',
            is_active INTEGER DEFAULT 0,
            created_at TIMESTAMP NOT NULL,
            updated_at TIMESTAMP NOT NULL
        )
    ''')
    print("✅ Table 'employees' créée (modèle presence.py)")
    
    # Table agents (modèle production.py)
    cursor.execute('''
        CREATE TABLE agents (
            id TEXT PRIMARY KEY,
            matricule TEXT NOT NULL,
            nom TEXT NOT NULL,
            postnom TEXT,
            prenom TEXT,
            sexe TEXT NOT NULL,
            dateNaissance TIMESTAMP NOT NULL,
            lieuNaissance TEXT NOT NULL,
            nationalite TEXT DEFAULT 'Congolaise',
            provinceOrigine TEXT NOT NULL,
            villeResidence TEXT NOT NULL,
            adresseComplete TEXT NOT NULL,
            telephone TEXT UNIQUE,
            email TEXT NOT NULL UNIQUE,
            etatCivil TEXT DEFAULT 'célibataire',
            photo TEXT,
            statut TEXT DEFAULT 'actif',
            posteId INTEGER NOT NULL,
            gradeId INTEGER NOT NULL,
            categorieId INTEGER NOT NULL,
            affectationId INTEGER NOT NULL,
            chefId TEXT,
            situationAdministrative TEXT DEFAULT 'permanent',
            typeAgent TEXT DEFAULT 'temps plein',
            dateEmbauche TIMESTAMP,
            numCnas TEXT UNIQUE,
            numeroActeEngagement TEXT NOT NULL,
            situationFamiliale INTEGER DEFAULT 0,
            domaineEtude TEXT NOT NULL,
            domaineRecherche TEXT NOT NULL,
            isConfirmed TEXT DEFAULT 'en attente'
        )
    ''')
    print("✅ Table 'agents' créée (modèle production.py)")
    
    # Table attendances (modèle production.py)
    cursor.execute('''
        CREATE TABLE attendances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_uuid TEXT NOT NULL,
            date TIMESTAMP NOT NULL,
            time_in TEXT NOT NULL,
            time_out TEXT,
            status TEXT NOT NULL DEFAULT 'present',
            work_duration INTEGER,
            late_duration INTEGER,
            notes TEXT,
            device_id TEXT,
            verification_method TEXT,
            sync_status TEXT NOT NULL DEFAULT 'pending',
            timezone TEXT NOT NULL DEFAULT 'Africa/Lubumbashi',
            timestamp_kinyumba TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'attendances' créée (modèle production.py)")
    
    # Table rejected_logs (modèle production.py)
    cursor.execute('''
        CREATE TABLE rejected_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            employee_no TEXT NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            event_type TEXT NOT NULL,
            rejection_reason TEXT NOT NULL,
            raw_data TEXT,
            timezone TEXT NOT NULL DEFAULT 'Africa/Lubumbashi',
            timestamp_kinyumba TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'rejected_logs' créée (modèle production.py)")
    
    # ========================================
    # TABLES SYSTEME (BasePresence)
    # ========================================
    
    # Table system_settings (modèle settings.py)
    cursor.execute('''
        CREATE TABLE system_settings (
            id INTEGER PRIMARY KEY,
            category TEXT NOT NULL,
            key_name TEXT NOT NULL,
            value TEXT,
            data_type TEXT DEFAULT 'string',
            description TEXT,
            is_encrypted BOOLEAN DEFAULT FALSE,
            is_readonly BOOLEAN DEFAULT FALSE,
            validation_rules TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_by TEXT,
            UNIQUE(category, key_name)
        )
    ''')
    print("✅ Table 'system_settings' créée")
    
    # Table biometric_terminals (modèle settings.py)
    cursor.execute('''
        CREATE TABLE biometric_terminals (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            ip_address TEXT NOT NULL,
            port INTEGER NOT NULL DEFAULT 8000,
            username TEXT,
            password TEXT,
            terminal_type TEXT DEFAULT 'hikvision',
            manufacturer TEXT DEFAULT 'hikvision',
            model TEXT,
            firmware_version TEXT,
            location TEXT,
            campus_id TEXT,
            building TEXT,
            floor TEXT,
            room TEXT,
            is_active BOOLEAN DEFAULT TRUE,
            sync_enabled BOOLEAN DEFAULT TRUE,
            last_sync TIMESTAMP,
            sync_status TEXT DEFAULT 'pending',
            timezone TEXT DEFAULT 'Africa/Lubumbashi',
            max_users INTEGER DEFAULT 10000,
            current_users INTEGER DEFAULT 0,
            api_version TEXT DEFAULT '1.0',
            connection_timeout INTEGER DEFAULT 30,
            retry_attempts INTEGER DEFAULT 3,
            retry_delay INTEGER DEFAULT 5,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by TEXT,
            updated_by TEXT,
            config_json TEXT,
            last_heartbeat TIMESTAMP,
            status TEXT DEFAULT 'offline'
        )
    ''')
    print("✅ Table 'biometric_terminals' créée")
    
    # Table terminal_users (modèle settings.py)
    cursor.execute('''
        CREATE TABLE terminal_users (
            id INTEGER PRIMARY KEY,
            terminal_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            user_type TEXT DEFAULT 'agent',
            sync_status TEXT DEFAULT 'pending',
            terminal_user_id TEXT,
            card_number TEXT,
            fingerprint_count INTEGER DEFAULT 0,
            face_count INTEGER DEFAULT 0,
            password_enabled BOOLEAN DEFAULT FALSE,
            last_sync TIMESTAMP,
            sync_error TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (terminal_id) REFERENCES biometric_terminals(id)
        )
    ''')
    print("✅ Table 'terminal_users' créée")
    
    # Table settings_audit_logs (modèle settings.py)
    cursor.execute('''
        CREATE TABLE settings_audit_logs (
            id INTEGER PRIMARY KEY,
            setting_id INTEGER,
            action TEXT NOT NULL,
            old_value TEXT,
            new_value TEXT,
            changed_by TEXT,
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            user_agent TEXT,
            reason TEXT,
            FOREIGN KEY (setting_id) REFERENCES system_settings(id)
        )
    ''')
    print("✅ Table 'settings_audit_logs' créée")
    
    # Table terminal_audit_logs (modèle settings.py)
    cursor.execute('''
        CREATE TABLE terminal_audit_logs (
            id INTEGER PRIMARY KEY,
            terminal_id TEXT NOT NULL,
            action TEXT NOT NULL,
            old_config TEXT,
            new_config TEXT,
            changed_by TEXT,
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            user_agent TEXT,
            reason TEXT,
            FOREIGN KEY (terminal_id) REFERENCES biometric_terminals(id)
        )
    ''')
    print("✅ Table 'terminal_audit_logs' créée")
    
    # Table settings_templates (modèle settings.py)
    cursor.execute('''
        CREATE TABLE settings_templates (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            category TEXT NOT NULL,
            template_data TEXT NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            usage_count INTEGER DEFAULT 0,
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_by TEXT
        )
    ''')
    print("✅ Table 'settings_templates' créée")
    
    # Table settings_backups (modèle settings.py)
    cursor.execute('''
        CREATE TABLE settings_backups (
            id INTEGER PRIMARY KEY,
            backup_name TEXT NOT NULL,
            backup_data TEXT NOT NULL,
            backup_type TEXT DEFAULT 'full',
            description TEXT,
            file_size INTEGER,
            checksum TEXT,
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            restored_at TIMESTAMP,
            restored_by TEXT
        )
    ''')
    print("✅ Table 'settings_backups' créée")
    
    # Table agent_cache (modèle settings.py)
    cursor.execute('''
        CREATE TABLE agent_cache (
            id INTEGER PRIMARY KEY,
            agent_id TEXT UNIQUE NOT NULL,
            agent_name TEXT NOT NULL,
            department TEXT,
            terminal_id TEXT,
            last_seen TIMESTAMP,
            sync_status TEXT DEFAULT 'pending',
            cache_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'agent_cache' créée")
    
    # ========================================
    # TABLES SUPPLEMENTAIRES (pour les scans)
    # ========================================
    
    # Table scans (pour les logs de scans biométriques)
    cursor.execute('''
        CREATE TABLE scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_matricule TEXT NOT NULL,
            agent_name TEXT NOT NULL,
            department TEXT,
            timestamp TIMESTAMP NOT NULL,
            event_type TEXT NOT NULL,
            status TEXT NOT NULL,
            device_id TEXT DEFAULT 'TEST001',
            campus_id TEXT DEFAULT 'TEST',
            raw_data TEXT,
            rejection_reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'scans' créée")
    
    # Table absences (pour la gestion des absences)
    cursor.execute('''
        CREATE TABLE absences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_id TEXT NOT NULL,
            agent_name TEXT NOT NULL,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            reason TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            approved_by TEXT,
            approved_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'absences' créée")
    
    # Table settings (ancienne compatibilité)
    cursor.execute('''
        CREATE TABLE settings (
            id INTEGER PRIMARY KEY,
            key_name TEXT NOT NULL UNIQUE,
            value TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'settings' créée (compatibilité)")
    
    print("\n🔧 Insertion des données de test...")
    
    # ========================================
    # INSERTION DES DONNÉES DE TEST
    # ========================================
    
    # Administrateur par défaut
    admin_password = "admin123"
    admin_hash = hashlib.sha256(admin_password.encode()).hexdigest()
    
    cursor.execute('''
        INSERT INTO admins (username, hashed_password, is_active)
        VALUES (?, ?, ?)
    ''', ('admin', admin_hash, True))
    print("✅ Administrateur 'admin' créé (mot de passe: admin123)")
    
    # Agents de test (avec bonnes valeurs d'enum)
    test_agents = [
        (
            'emp-001', 'EMP001', 'Mukendi', 'Kalala', 'Jean', 'M', now(), 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. Kasa-Vubu 123', '+243812345678', 'jean.mukendi@unigom.cd', 
            'célibataire', None, 'actif', 1, 1, 1, 1, None, 'permanent', 'temps plein', now(), 
            'CNAS001', 'ACTE001', 0, 'Informatique', 'Développement', 'confirmé'
        ),
        (
            'emp-002', 'EMP002', 'Kabeya', 'Tshibanda', 'Marie', 'F', now(), 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. Lumumba 456', '+243812345679', 'marie.kabeya@unigom.cd', 
            'marié(e)', None, 'actif', 2, 2, 2, 2, None, 'permanent', 'temps plein', now(), 
            'CNAS002', 'ACTE002', 1, 'RH', 'Administration', 'confirmé'
        ),
        (
            'emp-003', 'EMP003', 'Mutombo', 'Kasongo', 'Pierre', 'M', now(), 'Likasi', 'Congolaise', 
            'Haut-Katanga', 'Likasi', 'Av. Mzee 789', '+243812345680', 'pierre.mutombo@unigom.cd', 
            'marié(e)', None, 'actif', 3, 3, 3, 3, None, 'contractuel', 'temps plein', now(), 
            'CNAS003', 'ACTE003', 2, 'Finance', 'Comptabilité', 'confirmé'
        ),
        (
            'emp-004', 'EMP004', 'Ntumba', 'Lukoki', 'Sophie', 'F', now(), 'Kolwezi', 'Congolaise', 
            'Lualaba', 'Kolwezi', 'Av. Indépendance 321', '+243812345681', 'sophie.ntumba@unigom.cd', 
            'célibataire', None, 'actif', 4, 4, 4, 4, None, 'permanent', 'temps plein', now(), 
            'CNAS004', 'ACTE004', 0, 'Logistique', 'Gestion', 'confirmé'
        ),
        (
            'emp-005', 'EMP005', 'Mbuyu', 'Kabongo', 'Thomas', 'M', now(), 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. 10 Juin 654', '+243812345682', 'thomas.mbuyu@unigom.cd', 
            'marié(e)', None, 'actif', 5, 5, 5, 5, None, 'stagiaire', 'temps partiel', now(), 
            'CNAS005', 'ACTE005', 1, 'Informatique', 'Support', 'en attente'
        )
    ]
    
    cursor.executemany('''
        INSERT INTO agents (
            id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite,
            provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo,
            statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative,
            typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale,
            domaineEtude, domaineRecherche, isConfirmed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', test_agents)
    print(f"✅ {len(test_agents)} agents de test créés")
    
    # Employees de test (structure complète)
    test_employees = [
        (
            'emp-001', 'EMP001', 'Mukendi', 'Kalala', 'Jean', 'M', '1990-01-15', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. Kasa-Vubu 123', '+243812345678', 'jean.mukendi@unigom.cd', 
            'célibataire', None, 'actif', 1, 1, 1, 1, None, 'permanent', 'temps plein', '2020-01-15', 
            'CNAS001', 'ACTE001', 0, 'Informatique', 'Développement', 'confirmé', 1,
            now(), now()
        ),
        (
            'emp-002', 'EMP002', 'Kabeya', 'Tshibanda', 'Marie', 'F', '1992-05-20', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. Lumumba 456', '+243812345679', 'marie.kabeya@unigom.cd', 
            'marié(e)', None, 'actif', 2, 2, 2, 2, None, 'permanent', 'temps plein', '2019-03-10', 
            'CNAS002', 'ACTE002', 1, 'RH', 'Administration', 'confirmé', 1,
            now(), now()
        ),
        (
            'emp-003', 'EMP003', 'Mutombo', 'Kasongo', 'Pierre', 'M', '1988-11-30', 'Likasi', 'Congolaise', 
            'Haut-Katanga', 'Likasi', 'Av. Mzee 789', '+243812345680', 'pierre.mutombo@unigom.cd', 
            'marié(e)', None, 'actif', 3, 3, 3, 3, None, 'contractuel', 'temps plein', '2021-06-01', 
            'CNAS003', 'ACTE003', 2, 'Finance', 'Comptabilité', 'confirmé', 1,
            now(), now()
        ),
        (
            'emp-004', 'EMP004', 'Ntumba', 'Lukoki', 'Sophie', 'F', '1995-08-12', 'Kolwezi', 'Congolaise', 
            'Lualaba', 'Kolwezi', 'Av. Indépendance 321', '+243812345681', 'sophie.ntumba@unigom.cd', 
            'célibataire', None, 'actif', 4, 4, 4, 4, None, 'permanent', 'temps plein', '2022-02-15', 
            'CNAS004', 'ACTE004', 0, 'Logistique', 'Gestion', 'confirmé', 1,
            now(), now()
        ),
        (
            'emp-005', 'EMP005', 'Mbuyu', 'Kabongo', 'Thomas', 'M', '1991-03-25', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. 10 Juin 654', '+243812345682', 'thomas.mbuyu@unigom.cd', 
            'marié(e)', None, 'actif', 5, 5, 5, 5, None, 'stagiaire', 'temps partiel', '2023-09-01', 
            'CNAS005', 'ACTE005', 1, 'Informatique', 'Support', 'en attente', 1,
            now(), now()
        )
    ]
    
    cursor.executemany('''
        INSERT INTO employees (
            id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite,
            provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo,
            statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative,
            typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale,
            domaineEtude, domaineRecherche, isConfirmed, is_active, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', test_employees)
    print(f"✅ {len(test_employees)} employés de test créés")
    
    # Paramètres système par défaut
    system_settings_data = [
        ('system', 'jwt_secret_key', 'your-secret-key-here', 'string', 'JWT secret key', 0, 0, None),
        ('system', 'jwt_algorithm', 'HS256', 'string', 'JWT algorithm', 0, 0, None),
        ('system', 'jwt_expire_minutes', '30', 'integer', 'JWT expiration in minutes', 0, 0, None),
        ('system', 'company_name', 'UNIGOM Biométrie', 'string', 'Nom de l\'entreprise', 0, 0, None),
        ('system', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire', 0, 0, None),
        ('attendance', 'work_start_time', '08:00', 'string', 'Heure de début de travail', 0, 0, None),
        ('attendance', 'work_end_time', '17:00', 'string', 'Heure de fin de travail', 0, 0, None),
        ('attendance', 'max_failed_attempts', '5', 'integer', 'Nombre max de tentatives échouées', 0, 0, None),
        ('attendance', 'lockout_duration', '30', 'integer', 'Durée de verrouillage (minutes)', 0, 0, None),
        ('biometric', 'sync_interval', '300', 'integer', 'Intervalle de sync (secondes)', 0, 0, None),
        ('biometric', 'max_retries', '3', 'integer', 'Nombre max de tentatives de connexion', 0, 0, None),
        ('biometric', 'connection_timeout', '30', 'integer', 'Timeout de connexion (secondes)', 0, 0, None)
    ]
    
    cursor.executemany('''
        INSERT INTO system_settings (category, key_name, value, data_type, description, is_encrypted, is_readonly, validation_rules)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', system_settings_data)
    print(f"✅ {len(system_settings_data)} paramètres système créés")
    
    # Terminal biométrique de test
    cursor.execute('''
        INSERT INTO biometric_terminals (
            id, name, ip_address, port, username, password, terminal_type, manufacturer,
            location, campus_id, is_active, sync_enabled, timezone, max_users,
            created_at, updated_at, created_by, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        'TERM001', 'Terminal Principal', '192.168.1.100', 8000, 'admin', 'admin123',
        'hikvision', 'hikvision', 'Siège Social', 'MAIN', True, True,
        'Africa/Lubumbashi', 10000, now(), now(), 'admin', 'offline'
    ))
    print("✅ Terminal biométrique de test créé")
    
    # Données de test pour attendances
    attendance_data = []
    for emp_id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite, provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo, statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative, typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale, domaineEtude, domaineRecherche, isConfirmed, is_active, created_at, updated_at in test_employees:
        
        full_name = f"{nom} {prenom} {postnom}".strip()
        department = f"Département {affectationId}"
        
        for day in range(7):  # 7 derniers jours
            base_date = now() - timedelta(days=day)
            
            # Pointage d'entrée
            time_in = base_date.replace(hour=8, minute=random.randint(0, 30))
            attendance_data.append((
                emp_id, full_name, base_date.date(), 
                time_in.strftime('%H:%M:%S'), None, 'present',
                None, None, None, 'pending', 'Africa/Lubumbashi', time_in
            ))
            
            # Pointage de sortie (90% du temps)
            if random.random() < 0.9:
                time_out = base_date.replace(hour=17, minute=random.randint(0, 30))
                attendance_data.append((
                    emp_id, full_name, base_date.date(),
                    time_in.strftime('%H:%M:%S'), time_out.strftime('%H:%M:%S'), 'present',
                    None, None, None, 'pending', 'Africa/Lubumbashi', time_in
                ))
    
    cursor.executemany('''
        INSERT INTO attendances (agent_uuid, agent_name, date, time_in, time_out, status, work_duration, late_duration, notes, sync_status, timezone, timestamp_kinyumba)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', attendance_data)
    print(f"✅ {len(attendance_data)} enregistrements d'attendance créés")
    
    # Agent cache
    agent_cache_data = []
    for emp_id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite, provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo, statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative, typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale, domaineEtude, domaineRecherche, isConfirmed, is_active, created_at, updated_at in test_employees:
        
        full_name = f"{nom} {prenom} {postnom}".strip()
        department = f"Département {affectationId}"
        agent_cache_data.append((emp_id, full_name, department, 'TERM001', now(), 'synced', None))
    
    cursor.executemany('''
        INSERT INTO agent_cache (agent_id, agent_name, department, terminal_id, last_seen, sync_status, cache_data)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', agent_cache_data)
    print(f"✅ {len(agent_cache_data)} entrées agent_cache créées")
    
    # Rejected logs de test
    rejected_logs_data = [
        (now() - timedelta(hours=2), 'TERM001', 'UNKNOWN', 'check_in', 'Employé non trouvé', '{"test": "data"}'),
        (now() - timedelta(hours=1), 'TERM001', 'EMP999', 'check_in', 'Matricule invalide', '{"test": "data"}')
    ]
    
    cursor.executemany('''
        INSERT INTO rejected_logs (timestamp, device_id, employee_no, event_type, rejection_reason, raw_data, timezone, timestamp_kinyumba)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', rejected_logs_data)
    print(f"✅ {len(rejected_logs_data)} rejets de test créés")
    
    # Validation et commit
    conn.commit()
    
    # Afficher le résumé
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    print(f"\n📊 Tables créées: {sorted(tables)}")
    
    # Compter les enregistrements
    summaries = [
        ('Administrateurs', 'admins'),
        ('Employés', 'employees'),
        ('Agents', 'agents'),
        ('Attendances', 'attendances'),
        ('Scans', 'scans'),
        ('Paramètres système', 'system_settings'),
        ('Terminaux', 'biometric_terminals'),
        ('Agent cache', 'agent_cache'),
        ('Rejected logs', 'rejected_logs')
    ]
    
    print("\n📈 Résumé des données:")
    for name, table in summaries:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"   - {name}: {count}")
        except sqlite3.OperationalError:
            print(f"   - {name}: 0")
    
    conn.close()
    
    print(f"\n🎉 Base de données SQLite '{db_path}' créée avec succès!")
    print("🔑 Identifiants de connexion:")
    print("   - Nom d'utilisateur: admin")
    print("   - Mot de passe: admin123")
    print("   - Base de données: test_local.db")
    print(f"   - Emplacement: {os.path.abspath(db_path)}")
    
    print("\n✅ Toutes les tables requises ont été créées selon les modèles SQLAlchemy!")

if __name__ == "__main__":
    create_complete_database()
