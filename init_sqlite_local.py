#!/usr/bin/env python3
"""
Initialisation de la base de données SQLite pour les tests locaux
UNIGOM Biométrie - Configuration Locale
"""

import sqlite3
import hashlib
import os
from datetime import datetime, timedelta
import random

# Créer des références locales pour éviter les conflits
now = datetime.now

def create_database():
    """Créer la base de données SQLite avec toutes les tables nécessaires"""
    
    # Nom de la base de données
    db_path = "test_local.db"
    
    # Supprimer l'ancienne base si elle existe
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"✅ Ancienne base de données {db_path} supprimée")
    
    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("🚀 Création de la base de données SQLite pour tests locaux...")
    print("=" * 60)
    
    # Table des administrateurs
    cursor.execute('''
        CREATE TABLE admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            failed_attempts INTEGER DEFAULT 0,
            locked_until TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    print("✅ Table 'admins' créée")
    
    # Table agents (pour le service employee_mapping)
    cursor.execute('''
        CREATE TABLE agents (
            id TEXT PRIMARY KEY,
            matricule VARCHAR(50) NOT NULL,
            nom VARCHAR(255) NOT NULL,
            postnom VARCHAR(255),
            prenom VARCHAR(255),
            sexe VARCHAR(10) NOT NULL,
            dateNaissance VARCHAR(50) NOT NULL,
            lieuNaissance VARCHAR(255) NOT NULL,
            nationalite VARCHAR(255) DEFAULT 'Congolaise',
            provinceOrigine VARCHAR(255) NOT NULL,
            villeResidence VARCHAR(255) NOT NULL,
            adresseComplete TEXT NOT NULL,
            telephone VARCHAR(255),
            email VARCHAR(255) NOT NULL,
            etatCivil VARCHAR(50),
            photo VARCHAR(255),
            statut VARCHAR(50) DEFAULT 'actif',
            posteId INTEGER NOT NULL,
            gradeId INTEGER NOT NULL,
            categorieId INTEGER NOT NULL,
            affectationId INTEGER NOT NULL,
            chefId TEXT,
            situationAdministrative VARCHAR(50) DEFAULT 'permanent',
            typeAgent VARCHAR(50) DEFAULT 'temps plein',
            dateEmbauche VARCHAR(50),
            numCnas VARCHAR(255),
            numeroActeEngagement VARCHAR(100) NOT NULL,
            situationFamiliale INTEGER DEFAULT 0,
            domaineEtude VARCHAR(200) NOT NULL,
            domaineRecherche VARCHAR(200) NOT NULL,
            isConfirmed VARCHAR(50) DEFAULT 'en attente',
            created_at DATETIME NOT NULL,
            updated_at DATETIME NOT NULL
        )
    ''')
    print("✅ Table 'agents' créée (pour employee_mapping)")
    
    # Table employees (selon le modèle SQLAlchemy)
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
            created_at DATETIME NOT NULL,
            updated_at DATETIME NOT NULL
        )
    ''')
    print("✅ Table 'employees' créée (structure complète)")
    
    # Table des scans biométriques
    cursor.execute('''
        CREATE TABLE scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_matricule VARCHAR(50) NOT NULL,
            agent_name VARCHAR(100) NOT NULL,
            department VARCHAR(50),
            timestamp TIMESTAMP NOT NULL,
            event_type VARCHAR(20) NOT NULL,
            status VARCHAR(20) NOT NULL,
            device_id VARCHAR(50) DEFAULT 'TEST001',
            campus_id VARCHAR(20) DEFAULT 'TEST',
            raw_data TEXT,
            rejection_reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (agent_matricule) REFERENCES employees(agent_matricule)
        )
    ''')
    print("✅ Table 'scans' créée")
    
    # Table des absences
    cursor.execute('''
        CREATE TABLE absences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_matricule VARCHAR(50) NOT NULL,
            agent_name VARCHAR(100) NOT NULL,
            department VARCHAR(50),
            date DATE NOT NULL,
            status VARCHAR(20) NOT NULL,
            reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (agent_matricule) REFERENCES employees(agent_matricule)
        )
    ''')
    print("✅ Table 'absences' créée")
    
    # Table des paramètres
    cursor.execute('''
        CREATE TABLE settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key VARCHAR(100) UNIQUE NOT NULL,
            value TEXT,
            description TEXT,
            category VARCHAR(50) DEFAULT 'general',
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'settings' créée")
    
    # Table des terminaux biométriques
    cursor.execute('''
        CREATE TABLE biometric_terminals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id VARCHAR(50) UNIQUE NOT NULL,
            device_name VARCHAR(100),
            ip_address VARCHAR(15),
            port INTEGER DEFAULT 4370,
            campus_id VARCHAR(20) DEFAULT 'TEST',
            is_active BOOLEAN DEFAULT TRUE,
            last_seen TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'biometric_terminals' créée")
    
    # Table system_settings (requise par le backend)
    cursor.execute('''
        CREATE TABLE system_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category VARCHAR(50) NOT NULL,
            key_name VARCHAR(100) NOT NULL,
            value TEXT,
            data_type VARCHAR(20) DEFAULT 'string',
            description TEXT,
            is_encrypted BOOLEAN DEFAULT FALSE,
            is_readonly BOOLEAN DEFAULT FALSE,
            validation_rules TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_by VARCHAR(50),
            UNIQUE(category, key_name)
        )
    ''')
    print("✅ Table 'system_settings' créée")
    
    # Table attendances (pour le dashboard)
    cursor.execute('''
        CREATE TABLE attendances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_uuid TEXT NOT NULL,
            full_name TEXT NOT NULL,
            status VARCHAR(20) NOT NULL,
            time_in TIMESTAMP,
            time_out TIMESTAMP,
            date DATE NOT NULL,
            device_id VARCHAR(50),
            department TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'attendances' créée")
    
    # Table agent_cache (pour le service d'absences)
    cursor.execute('''
        CREATE TABLE agent_cache (
            uuid TEXT PRIMARY KEY,
            agent_name TEXT NOT NULL,
            department TEXT,
            last_seen TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'agent_cache' créée")
    
    # Table rejected_logs (pour les scans rejetés)
    cursor.execute('''
        CREATE TABLE rejected_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TIMESTAMP NOT NULL,
            agent_matricule TEXT,
            agent_name TEXT,
            device_id TEXT,
            rejection_reason TEXT,
            raw_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ Table 'rejected_logs' créée")
    
    # Table biometric_terminals (supprimer l'ancienne et recréer)
    cursor.execute('DROP TABLE IF EXISTS biometric_terminals')
    
    # Table biometric_terminals améliorée (selon le modèle attendu)
    cursor.execute('''
        CREATE TABLE biometric_terminals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            location TEXT,
            ip TEXT,
            port INTEGER DEFAULT 4370,
            ehome_port INTEGER DEFAULT 7660,
            ehome_server_ip TEXT,
            ehome_device_account TEXT,
            ehome_key TEXT,
            device_model TEXT,
            firmware_version TEXT,
            serial_number TEXT,
            status VARCHAR(20) DEFAULT 'active',
            last_sync TIMESTAMP,
            last_seen TIMESTAMP,
            battery_level INTEGER,
            storage_used INTEGER,
            users_count INTEGER DEFAULT 0,
            enabled BOOLEAN DEFAULT TRUE,
            config TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_by TEXT
        )
    ''')
    print("✅ Table 'biometric_terminals' améliorée créée")
    
    print("\n🔧 Insertion des données de test...")
    
    # Insertion de l'administrateur par défaut
    admin_password = "admin123"
    admin_hash = hashlib.sha256(admin_password.encode()).hexdigest()
    
    cursor.execute('''
        INSERT INTO admins (username, hashed_password, is_active)
        VALUES (?, ?, ?)
    ''', ('admin', admin_hash, True))
    print("✅ Administrateur 'admin' créé (mot de passe: admin123)")
    
    # Insertion des agents de test (pour employee_mapping)
    test_agents = [
        (
            'emp-001', 'EMP001', 'Mukendi', 'Kalala', 'Jean', 'M', '1990-01-15', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. Kasa-Vubu 123', '+243812345678', 'jean.mukendi@unigom.cd', 
            'célibataire', None, 'actif', 1, 1, 1, 1, None, 'permanent', 'temps plein', '2020-01-15', 
            'CNAS001', 'ACTE001', 0, 'Informatique', 'Développement', 'confirmé', 
            now(), now()
        ),
        (
            'emp-002', 'EMP002', 'Kabeya', 'Tshibanda', 'Marie', 'F', '1992-05-20', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. Lumumba 456', '+243812345679', 'marie.kabeya@unigom.cd', 
            'marié(e)', None, 'actif', 2, 2, 2, 2, None, 'permanent', 'temps plein', '2019-03-10', 
            'CNAS002', 'ACTE002', 1, 'RH', 'Administration', 'confirmé', 
            now(), now()
        ),
        (
            'emp-003', 'EMP003', 'Mutombo', 'Kasongo', 'Pierre', 'M', '1988-11-30', 'Likasi', 'Congolaise', 
            'Haut-Katanga', 'Likasi', 'Av. Mzee 789', '+243812345680', 'pierre.mutombo@unigom.cd', 
            'marié(e)', None, 'actif', 3, 3, 3, 3, None, 'contractuel', 'temps plein', '2021-06-01', 
            'CNAS003', 'ACTE003', 2, 'Finance', 'Comptabilité', 'confirmé', 
            now(), now()
        ),
        (
            'emp-004', 'EMP004', 'Ntumba', 'Lukoki', 'Sophie', 'F', '1995-08-12', 'Kolwezi', 'Congolaise', 
            'Lualaba', 'Kolwezi', 'Av. Indépendance 321', '+243812345681', 'sophie.ntumba@unigom.cd', 
            'célibataire', None, 'actif', 4, 4, 4, 4, None, 'permanent', 'temps plein', '2022-02-15', 
            'CNAS004', 'ACTE004', 0, 'Logistique', 'Gestion', 'confirmé', 
            now(), now()
        ),
        (
            'emp-005', 'EMP005', 'Mbuyu', 'Kabongo', 'Thomas', 'M', '1991-03-25', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. 10 Juin 654', '+243812345682', 'thomas.mbuyu@unigom.cd', 
            'marié(e)', None, 'actif', 5, 5, 5, 5, None, 'stage', 'temps partiel', '2023-09-01', 
            'CNAS005', 'ACTE005', 1, 'Informatique', 'Support', 'en attente', 
            now(), now()
        )
    ]
    
    cursor.executemany('''
        INSERT INTO agents (
            id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite,
            provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo,
            statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative,
            typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale,
            domaineEtude, domaineRecherche, isConfirmed, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', test_agents)
    print(f"✅ {len(test_agents)} agents de test créés (pour employee_mapping)")
    
    # Insertion des employés de test (structure complète)
    test_employees = [
        (
            'emp-001', 'EMP001', 'Mukendi', 'Kalala', 'Jean', 'M', '1990-01-15', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. Kasa-Vubu 123', '+243812345678', 'jean.mukendi@unigom.cd', 
            'Célibataire', None, 'actif', 1, 1, 1, 1, None, 'permanent', 'temps plein', '2020-01-15', 
            'CNAS001', 'ACTE001', 0, 'Informatique', 'Développement', 'confirmé', 1, 
            now(), now()
        ),
        (
            'emp-002', 'EMP002', 'Kabeya', 'Tshibanda', 'Marie', 'F', '1992-05-20', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. Lumumba 456', '+243812345679', 'marie.kabeya@unigom.cd', 
            'Mariée', None, 'actif', 2, 2, 2, 2, None, 'permanent', 'temps plein', '2019-03-10', 
            'CNAS002', 'ACTE002', 1, 'RH', 'Administration', 'confirmé', 1, 
            now(), now()
        ),
        (
            'emp-003', 'EMP003', 'Mutombo', 'Kasongo', 'Pierre', 'M', '1988-11-30', 'Likasi', 'Congolaise', 
            'Haut-Katanga', 'Likasi', 'Av. Mzee 789', '+243812345680', 'pierre.mutombo@unigom.cd', 
            'Marié', None, 'actif', 3, 3, 3, 3, None, 'contractuel', 'temps plein', '2021-06-01', 
            'CNAS003', 'ACTE003', 2, 'Finance', 'Comptabilité', 'confirmé', 1, 
            now(), now()
        ),
        (
            'emp-004', 'EMP004', 'Ntumba', 'Lukoki', 'Sophie', 'F', '1995-08-12', 'Kolwezi', 'Congolaise', 
            'Lualaba', 'Kolwezi', 'Av. Indépendance 321', '+243812345681', 'sophie.ntumba@unigom.cd', 
            'Célibataire', None, 'actif', 4, 4, 4, 4, None, 'permanent', 'temps plein', '2022-02-15', 
            'CNAS004', 'ACTE004', 0, 'Logistique', 'Gestion', 'confirmé', 1, 
            now(), now()
        ),
        (
            'emp-005', 'EMP005', 'Mbuyu', 'Kabongo', 'Thomas', 'M', '1991-03-25', 'Lubumbashi', 'Congolaise', 
            'Haut-Katanga', 'Lubumbashi', 'Av. 10 Juin 654', '+243812345682', 'thomas.mbuyu@unigom.cd', 
            'Marié', None, 'actif', 5, 5, 5, 5, None, 'stage', 'temps partiel', '2023-09-01', 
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
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', test_employees)
    print(f"✅ {len(test_employees)} employés de test créés (structure complète)")
    
    # Insertion de scans de test
    test_scans = []
    
    for i, (emp_id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite, 
            provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo, 
            statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative, 
            typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale, domaineEtude, 
            domaineRecherche, isConfirmed, is_active, created_at, updated_at) in enumerate(test_employees):
        
        # Construire le nom complet
        full_name = f"{nom} {prenom} {postnom}".strip()
        department = f"Département {affectationId}"
        
        # Générons quelques scans pour chaque employé
        for day in range(5):  # 5 derniers jours
            base_date = now() - timedelta(days=day)
            
            # Scan d'entrée
            test_scans.append((
                matricule, full_name, department,
                base_date.replace(hour=8, minute=random.randint(0, 30)),
                'check_in', 'present', 'TEST001', 'TEST', None, None
            ))
            
            # Scan de sortie (90% du temps)
            if random.random() < 0.9:
                test_scans.append((
                    matricule, full_name, department,
                    base_date.replace(hour=17, minute=random.randint(0, 30)),
                    'check_out', 'present', 'TEST001', 'TEST', None, None
                ))
    
    cursor.executemany('''
        INSERT INTO scans (agent_matricule, agent_name, department, timestamp, event_type, status, device_id, campus_id, raw_data, rejection_reason)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', test_scans)
    print(f"✅ {len(test_scans)} scans de test créés")
    
    # Insertion des paramètres par défaut
    default_settings = [
        ('company_name', 'UNIGOM Test', 'Nom de l\'entreprise', 'general'),
        ('timezone', 'Africa/Lubumbashi', 'Fuseau horaire', 'general'),
        ('work_start_time', '08:00', 'Heure de début de travail', 'schedule'),
        ('work_end_time', '17:00', 'Heure de fin de travail', 'schedule'),
        ('max_failed_attempts', '5', 'Nombre max de tentatives échouées', 'security'),
        ('lockout_minutes', '15', 'Durée de verrouillage (minutes)', 'security'),
        ('biometric_timeout', '30', 'Timeout pour les terminaux biométriques', 'biometric')
    ]
    
    cursor.executemany('''
        INSERT INTO settings (key, value, description, category)
        VALUES (?, ?, ?, ?)
    ''', default_settings)
    print(f"✅ {len(default_settings)} paramètres par défaut créés")
    
    # Insertion d'un terminal biométrique de test (version améliorée)
    cursor.execute('''
        INSERT INTO biometric_terminals (name, location, ip, port, ehome_port, ehome_server_ip, ehome_device_account, ehome_key, device_model, firmware_version, serial_number, status, enabled, users_count)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', ('Terminal Test Principal', 'Bureau Principal', '127.0.0.1', 4370, 7660, 'localhost', 'TestDevice', 'test123', 'DS-K1T604S', 'v1.0.0', 'TEST001', 'active', True, 5))
    print("✅ Terminal biométrique de test créé")
    
    # Insertion des system_settings requis par le backend
    system_settings_data = [
        ('biometric_terminals', 'HIK001', '127.0.0.1', 'string', 'Terminal Hikvision principal', 0, 0, None),
        ('biometric_terminals', 'HIK001_PORT', '4370', 'integer', 'Port du terminal Hikvision', 0, 0, None),
        ('biometric_terminals', 'HIK001_USERNAME', 'admin', 'string', 'Utilisateur terminal', 0, 0, None),
        ('biometric_terminals', 'HIK001_PASSWORD', 'test123', 'string', 'Mot de passe terminal', 1, 0, None),
        ('biometric_terminals', 'HIK001_ENABLED', 'true', 'boolean', 'Terminal activé', 0, 0, None),
        ('biometric_terminals', 'HIK001_CAMPUS', 'TEST', 'string', 'Campus du terminal', 0, 0, None),
        ('system', 'jwt_secret_key', 'local_test_secret_key_2026_biometrie_system', 'string', 'Clé secrète JWT', 0, 0, None),
        ('system', 'jwt_algorithm', 'HS256', 'string', 'Algorithme JWT', 0, 0, None),
        ('system', 'jwt_expire_minutes', '1440', 'integer', 'Expiration JWT (minutes)', 0, 0, None),
        ('system', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire', 0, 0, None),
        ('attendance', 'work_start_time', '08:00', 'string', 'Heure de début de travail', 0, 0, None),
        ('attendance', 'work_end_time', '17:00', 'string', 'Heure de fin de travail', 0, 0, None)
    ]
    
    cursor.executemany('''
        INSERT INTO system_settings (category, key_name, value, data_type, description, is_encrypted, is_readonly, validation_rules)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', system_settings_data)
    print(f"✅ {len(system_settings_data)} paramètres système créés")
    
    # Insertion d'attendances de test (pour le dashboard)
    attendance_data = []
    for i, (emp_id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite, 
            provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo, 
            statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative, 
            typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale, domaineEtude, 
            domaineRecherche, isConfirmed, is_active, created_at, updated_at) in enumerate(test_employees):
        
        full_name = f"{nom} {prenom} {postnom}".strip()
        department = f"Département {affectationId}"
        
        for day in range(7):  # 7 derniers jours
            base_date = now() - timedelta(days=day)
            
            # Pointage d'entrée
            time_in = base_date.replace(hour=8, minute=random.randint(0, 30))
            attendance_data.append((
                emp_id, full_name, 'present', time_in, None, 
                base_date.date(), 'TEST001', department
            ))
            
            # Pointage de sortie (90% du temps)
            if random.random() < 0.9:
                time_out = base_date.replace(hour=17, minute=random.randint(0, 30))
                attendance_data.append((
                    emp_id, full_name, 'present', time_in, time_out,
                    base_date.date(), 'TEST001', department
                ))
    
    cursor.executemany('''
        INSERT INTO attendances (agent_uuid, full_name, status, time_in, time_out, date, device_id, department)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', attendance_data)
    print(f"✅ {len(attendance_data)} enregistrements d'attendance créés")
    
    # Insertion d'agent_cache de test
    agent_cache_data = []
    for emp_id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite, provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo, statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative, typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale, domaineEtude, domaineRecherche, isConfirmed, is_active, created_at, updated_at in test_employees:
        
        full_name = f"{nom} {prenom} {postnom}".strip()
        department = f"Département {affectationId}"
        agent_cache_data.append((emp_id, full_name, department, now()))
    
    cursor.executemany('''
        INSERT INTO agent_cache (uuid, agent_name, department, last_seen)
        VALUES (?, ?, ?, ?)
    ''', agent_cache_data)
    print(f"✅ {len(agent_cache_data)} entrées agent_cache créées")
    
    # Insertion de rejected_logs de test
    rejected_logs_data = [
        (now() - timedelta(hours=2), 'emp-999', 'Inconnu', 'TEST001', 'Employé non trouvé', '{"test": "data"}'),
        (now() - timedelta(hours=1), 'emp-001', 'Jean Mukendi', 'TEST001', 'Empreinte invalide', '{"test": "data"}')
    ]
    
    cursor.executemany('''
        INSERT INTO rejected_logs (timestamp, agent_matricule, agent_name, device_id, rejection_reason, raw_data)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', rejected_logs_data)
    print(f"✅ {len(rejected_logs_data)} rejets de test créés")
    
    # Validation et commit
    conn.commit()
    
    # Vérification
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"\n📊 Tables créées: {[table[0] for table in tables]}")
    
    # Comptage des enregistrements
    cursor.execute("SELECT COUNT(*) FROM admins")
    admin_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM employees")
    emp_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scans")
    scan_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM settings")
    settings_count = cursor.fetchone()[0]
    
    print(f"\n📈 Résumé des données:")
    print(f"   - Administrateurs: {admin_count}")
    print(f"   - Employés: {emp_count}")
    print(f"   - Scans: {scan_count}")
    print(f"   - Paramètres: {settings_count}")
    
    conn.close()
    
    print(f"\n🎉 Base de données SQLite '{db_path}' créée avec succès!")
    print("🔑 Identifiants de connexion:")
    print("   - Nom d'utilisateur: admin")
    print("   - Mot de passe: admin123")
    print(f"   - Base de données: {db_path}")
    print(f"   - Emplacement: {os.path.abspath(db_path)}")
    
    return db_path

if __name__ == "__main__":
    create_database()
