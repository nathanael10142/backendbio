#!/usr/bin/env python3
"""
Script de création complète de la base de données SQLite pour UNIGOM Biométrie
Contient toutes les tables nécessaires avec des données de test professionnelles
"""

import sqlite3
import uuid
import hashlib
import random
from datetime import datetime, timedelta
import json

# Connexion à la base de données SQLite
conn = sqlite3.connect('unigom_biometric_test.db')
cursor = conn.cursor()

# Activation des contraintes étrangères
cursor.execute("PRAGMA foreign_keys = ON")

# Nettoyage complet de la base de données
print("🗑️ Nettoyage de la base de données existante...")
tables_to_check = [
    'settings_audit_logs', 'terminal_audit_logs', 'terminal_users', 
    'settings_backups', 'settings_templates', 'biometric_terminals',
    'system_settings', 'rejected_logs', 'attendances', 'admins', 'employees', 'agents'
]

for table in tables_to_check:
    cursor.execute(f"DROP TABLE IF EXISTS {table}")

print("✅ Base de données nettoyée")

# ============================================
# CRÉATION DES TABLES PRINCIPALES
# ============================================

print("\n📋 Création des tables principales...")

# Table des employés (Base Presence)
cursor.execute('''
    CREATE TABLE employees (
        id TEXT PRIMARY KEY,
        matricule TEXT NOT NULL UNIQUE,
        nom TEXT NOT NULL,
        postnom TEXT,
        prenom TEXT,
        sexe TEXT NOT NULL CHECK (sexe IN ('M', 'F', 'Autres')),
        dateNaissance TEXT NOT NULL,
        lieuNaissance TEXT NOT NULL,
        nationalite TEXT DEFAULT 'Congolaise',
        provinceOrigine TEXT NOT NULL,
        villeResidence TEXT NOT NULL,
        adresseComplete TEXT NOT NULL,
        telephone TEXT,
        email TEXT NOT NULL UNIQUE,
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
        numCnas TEXT UNIQUE,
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

# Table des agents (Base Production)
cursor.execute('''
    CREATE TABLE agents (
        id TEXT PRIMARY KEY,
        matricule TEXT NOT NULL UNIQUE,
        nom TEXT NOT NULL,
        postnom TEXT,
        prenom TEXT,
        sexe TEXT NOT NULL CHECK (sexe IN ('M', 'F', 'Autres')),
        dateNaissance DATETIME NOT NULL,
        lieuNaissance TEXT NOT NULL,
        nationalite TEXT DEFAULT 'Congolaise',
        provinceOrigine TEXT NOT NULL,
        villeResidence TEXT NOT NULL,
        adresseComplete TEXT NOT NULL,
        telephone TEXT UNIQUE,
        email TEXT NOT NULL UNIQUE,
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
        dateEmbauche DATETIME,
        numCnas TEXT UNIQUE,
        numeroActeEngagement TEXT NOT NULL,
        situationFamiliale INTEGER DEFAULT 0,
        domaineEtude TEXT NOT NULL,
        domaineRecherche TEXT NOT NULL,
        isConfirmed TEXT DEFAULT 'en attente'
    )
''')

# Table des administrateurs
cursor.execute('''
    CREATE TABLE admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        hashed_password TEXT NOT NULL,
        is_active BOOLEAN DEFAULT 1,
        failed_attempts INTEGER DEFAULT 0,
        locked_until DATETIME,
        created_at DATETIME NOT NULL,
        last_login DATETIME
    )
''')

# Table des pointages (attendances)
cursor.execute('''
    CREATE TABLE attendances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent_uuid TEXT NOT NULL,
        date DATETIME NOT NULL,
        time_in TEXT NOT NULL,
        time_out TEXT,
        status TEXT DEFAULT 'present',
        work_duration INTEGER,
        late_duration INTEGER,
        notes TEXT,
        device_id TEXT,
        verification_method TEXT,
        sync_status TEXT DEFAULT 'pending',
        timezone TEXT DEFAULT 'Africa/Lubumbashi',
        timestamp_kinyumba DATETIME NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (agent_uuid) REFERENCES agents(id)
    )
''')

# Table des logs rejetés
cursor.execute('''
    CREATE TABLE rejected_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id TEXT NOT NULL,
        employee_no TEXT NOT NULL,
        timestamp DATETIME NOT NULL,
        event_type TEXT NOT NULL,
        rejection_reason TEXT NOT NULL,
        raw_data TEXT,
        timezone TEXT DEFAULT 'Africa/Lubumbashi',
        timestamp_kinyumba DATETIME NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
''')

# ============================================
# TABLES DES PARAMÈTRES SYSTÈME
# ============================================

print("⚙️ Création des tables de paramètres...")

# Table des paramètres système
cursor.execute('''
    CREATE TABLE system_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        key_name TEXT NOT NULL,
        value TEXT,
        data_type TEXT DEFAULT 'string',
        description TEXT,
        is_encrypted BOOLEAN DEFAULT 0,
        is_readonly BOOLEAN DEFAULT 0,
        validation_rules TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_by TEXT,
        UNIQUE(category, key_name)
    )
''')

# Table des terminaux biométriques
cursor.execute('''
    CREATE TABLE biometric_terminals (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        location TEXT,
        ip TEXT NOT NULL,
        port INTEGER DEFAULT 80,
        ehome_port INTEGER DEFAULT 7660,
        ehome_server_ip TEXT,
        ehome_device_account TEXT,
        ehome_key TEXT,
        device_model TEXT,
        firmware_version TEXT,
        serial_number TEXT,
        status TEXT DEFAULT 'offline',
        last_sync DATETIME,
        last_seen DATETIME,
        battery_level INTEGER,
        storage_used INTEGER,
        users_count INTEGER DEFAULT 0,
        enabled BOOLEAN DEFAULT 1,
        config TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_by TEXT
    )
''')

# Table des utilisateurs de terminaux
cursor.execute('''
    CREATE TABLE terminal_users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        terminal_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        employee_id TEXT NOT NULL,
        user_name TEXT NOT NULL,
        fingerprint_template BLOB,
        face_template BLOB,
        card_id TEXT,
        pin_code TEXT,
        access_level TEXT DEFAULT 'user',
        last_sync DATETIME,
        sync_status TEXT DEFAULT 'pending',
        sync_error TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (terminal_id) REFERENCES biometric_terminals(id)
    )
''')

# Table des logs d'audit des paramètres
cursor.execute('''
    CREATE TABLE settings_audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        setting_id INTEGER,
        user_id TEXT NOT NULL,
        action TEXT NOT NULL,
        old_value TEXT,
        new_value TEXT,
        change_reason TEXT,
        ip_address TEXT,
        user_agent TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (setting_id) REFERENCES system_settings(id)
    )
''')

# Table des logs d'audit des terminaux
cursor.execute('''
    CREATE TABLE terminal_audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        terminal_id TEXT,
        user_id TEXT NOT NULL,
        action TEXT NOT NULL,
        details TEXT,
        ip_address TEXT,
        user_agent TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (terminal_id) REFERENCES biometric_terminals(id)
    )
''')

# Table des templates de paramètres
cursor.execute('''
    CREATE TABLE settings_templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        description TEXT,
        category TEXT NOT NULL,
        template_data TEXT NOT NULL,
        is_default BOOLEAN DEFAULT 0,
        is_active BOOLEAN DEFAULT 1,
        created_by TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_by TEXT
    )
''')

# Table des sauvegardes de paramètres
cursor.execute('''
    CREATE TABLE settings_backups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        backup_name TEXT NOT NULL,
        description TEXT,
        backup_data TEXT NOT NULL,
        backup_type TEXT DEFAULT 'manual',
        created_by TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        file_size INTEGER,
        checksum TEXT
    )
''')

# ============================================
# CRÉATION DES INDEX
# ============================================

print("🔍 Création des index...")

# Index pour les employés
cursor.execute("CREATE INDEX idx_employees_matricule ON employees(matricule)")
cursor.execute("CREATE INDEX idx_employees_email ON employees(email)")
cursor.execute("CREATE INDEX idx_employees_posteId ON employees(posteId)")
cursor.execute("CREATE INDEX idx_employees_gradeId ON employees(gradeId)")
cursor.execute("CREATE INDEX idx_employees_affectationId ON employees(affectationId)")
cursor.execute("CREATE INDEX idx_employees_is_active ON employees(is_active)")

# Index pour les agents
cursor.execute("CREATE INDEX idx_agents_matricule ON agents(matricule)")
cursor.execute("CREATE INDEX idx_agents_email ON agents(email)")
cursor.execute("CREATE INDEX idx_agents_statut ON agents(statut)")

# Index pour les pointages
cursor.execute("CREATE INDEX idx_attendances_agent_uuid ON attendances(agent_uuid)")
cursor.execute("CREATE INDEX idx_attendances_date ON attendances(date)")
cursor.execute("CREATE INDEX idx_attendances_status ON attendances(status)")
cursor.execute("CREATE INDEX idx_attendances_sync_status ON attendances(sync_status)")

# Index pour les terminaux
cursor.execute("CREATE INDEX idx_biometric_terminals_ip ON biometric_terminals(ip)")
cursor.execute("CREATE INDEX idx_biometric_terminals_status ON biometric_terminals(status)")
cursor.execute("CREATE INDEX idx_biometric_terminals_enabled ON biometric_terminals(enabled)")
cursor.execute("CREATE INDEX idx_biometric_terminals_last_seen ON biometric_terminals(last_seen)")

# Index pour les utilisateurs de terminaux
cursor.execute("CREATE INDEX idx_terminal_users_terminal_id ON terminal_users(terminal_id)")
cursor.execute("CREATE INDEX idx_terminal_users_employee_id ON terminal_users(employee_id)")
cursor.execute("CREATE INDEX idx_terminal_users_sync_status ON terminal_users(sync_status)")

# Index pour les paramètres
cursor.execute("CREATE INDEX idx_system_settings_category ON system_settings(category)")
cursor.execute("CREATE INDEX idx_system_settings_category_key ON system_settings(category, key_name)")

print("✅ Tables et index créés avec succès")

# ============================================
# GÉNÉRATION DES DONNÉES DE TEST
# ============================================

print("\n📊 Génération des données de test...")

def hash_password(password):
    """Hasher un mot de passe avec SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_uuid():
    """Générer un UUID"""
    return str(uuid.uuid4())

# Données de test pour les administrateurs
admins_data = [
    ('admin', hash_password('admin123'), True, 0, None, datetime.now(), None),
    ('superviseur', hash_password('super123'), True, 0, None, datetime.now(), None),
    ('rh_manager', hash_password('rh2024'), True, 0, None, datetime.now(), None),
    ('tech_admin', hash_password('tech2024'), True, 0, None, datetime.now(), None),
    ('audit_user', hash_password('audit2024'), True, 0, None, datetime.now(), None)
]

cursor.executemany('''
    INSERT INTO admins (username, hashed_password, is_active, failed_attempts, locked_until, created_at, last_login)
    VALUES (?, ?, ?, ?, ?, ?, ?)
''', admins_data)

# Données de test pour les employés
employees_data = []
current_time = datetime.now()

# Noms et prénoms congolais réalistes
noms = ['MUKUNA', 'KABONGO', 'LUBAYA', 'TSHIBANDA', 'MULUMBA', 'KANYINDA', 'LUBUNGU', 'MABIALA', 'KASONGO', 'NGOY']
postnoms = ['KALALA', 'MUAMBA', 'NTUMBA', 'MUKANDA', 'KABEYA', 'LUBAYA', 'TSHIMANGA', 'MUKENGE', 'KASANDA', 'NGOMA']
prenoms = ['Jean', 'Marie', 'Pierre', 'Joseph', 'Anne', 'Claude', 'François', 'Cécile', 'Paul', 'Louise']

provinces = ['Haut-Katanga', 'Lualaba', 'Kinshasa', 'Kongo Central', 'Kasai-Oriental', 'Katanga']
villes = ['Lubumbashi', 'Likasi', 'Kolwezi', 'Kamina', 'Kalemie', 'Mbuji-Mayi']

postes = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]  # IDs des postes
grades = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]   # IDs des grades
categories = [1, 2, 3, 4, 5]                # IDs des catégories
affectations = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]  # IDs des affectations

for i in range(50):  # 50 employés de test
    employee_id = generate_uuid()
    matricule = f"EMP{str(i+1).zfill(4)}"
    nom = random.choice(noms)
    postnom = random.choice(postnoms)
    prenom = random.choice(prenoms)
    sexe = random.choice(['M', 'F'])
    date_naissance = (current_time - timedelta(days=random.randint(20*365, 60*365))).strftime('%Y-%m-%d')
    lieu_naissance = random.choice(villes)
    province_origine = random.choice(provinces)
    ville_residence = random.choice(villes)
    adresse = f"Av. {random.randint(1, 100)} Quartier {random.choice(['Bel-Air', 'Kampemba', 'Kenya', 'Rwashi'])}, {ville_residence}"
    telephone = f"+243{random.randint(800000000, 999999999)}"
    email = f"{nom.lower()}.{prenom.lower()}.{i}@unigom.cd"
    etat_civil = random.choice(['célibataire', 'marié(e)', 'divorcé(e)'])
    statut = random.choice(['actif', 'actif', 'actif', 'suspendu'])  # Plus d'actifs
    poste_id = random.choice(postes)
    grade_id = random.choice(grades)
    categorie_id = random.choice(categories)
    affectation_id = random.choice(affectations)
    situation_admin = random.choice(['permanent', 'contractuel', 'contractuel', 'stagiaire'])
    type_agent = random.choice(['temps plein', 'temps plein', 'temps partiel'])
    date_embauche = (current_time - timedelta(days=random.randint(365, 10*365))).strftime('%Y-%m-%d')
    num_cnas = f"CNS-{str(random.randint(100000, 999999))}"
    numero_acte = f"ACTE-{str(random.randint(1000, 9999))}"
    domaine_etude = random.choice(['Informatique', 'Gestion', 'Droit', 'Économie', 'Sciences', 'Technique'])
    domaine_recherche = random.choice(['Administration', 'Finance', 'RH', 'Logistique', 'Technique', 'Communication'])
    is_confirmed = random.choice(['valider', 'valider', 'en attente'])
    is_active = 1 if statut == 'actif' else 0
    
    employees_data.append((
        employee_id, matricule, nom, postnom, prenom, sexe, date_naissance, lieu_naissance,
        'Congolaise', province_origine, ville_residence, adresse, telephone, email,
        etat_civil, None, statut, poste_id, grade_id, categorie_id, affectation_id,
        None, situation_admin, type_agent, date_embauche, num_cnas, numero_acte,
        0, domaine_etude, domaine_recherche, is_confirmed, is_active,
        current_time, current_time
    ))

cursor.executemany('''
    INSERT INTO employees (
        id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance,
        nationalite, provinceOrigine, villeResidence, adresseComplete, telephone, email,
        etatCivil, photo, statut, posteId, gradeId, categorieId, affectationId,
        chefId, situationAdministrative, typeAgent, dateEmbauche, numCnas, numeroActeEngagement,
        situationFamiliale, domaineEtude, domaineRecherche, isConfirmed, is_active,
        created_at, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
''', employees_data)

# Copier les employés vers la table agents (production)
cursor.execute('''
    INSERT INTO agents (
        id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance,
        nationalite, provinceOrigine, villeResidence, adresseComplete, telephone, email,
        etatCivil, photo, statut, posteId, gradeId, categorieId, affectationId,
        chefId, situationAdministrative, typeAgent, dateEmbauche, numCnas, numeroActeEngagement,
        situationFamiliale, domaineEtude, domaineRecherche, isConfirmed
    )
    SELECT id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance,
           nationalite, provinceOrigine, villeResidence, adresseComplete, telephone, email,
           etatCivil, photo, statut, posteId, gradeId, categorieId, affectationId,
           chefId, situationAdministrative, typeAgent, dateEmbauche, numCnas, numeroActeEngagement,
           situationFamiliale, domaineEtude, domaineRecherche, isConfirmed
    FROM employees
''')

# Données de test pour les terminaux biométriques
terminals_data = [
    ('TERM001', 'Terminal Principal - Siège', 'Siège UNIGOM - Batiment A', '192.168.1.101', 80, 7660, '192.168.1.100', 'admin', 'EHomeKey123', 'DS-K1T804BEF', 'V2.3.4', 'HK20240315001', 'online', current_time, current_time, 85, 45, 25, True, '{"timezone": "Africa/Lubumbashi", "auto_sync": true}', 'admin'),
    ('TERM002', 'Terminal Secondaire - RH', 'Département RH - 2ème étage', '192.168.1.102', 80, 7660, '192.168.1.100', 'admin', 'EHomeKey123', 'DS-K1T804BEF', 'V2.3.4', 'HK20240315002', 'online', current_time, current_time, 92, 38, 18, True, '{"timezone": "Africa/Lubumbashi", "auto_sync": true}', 'admin'),
    ('TERM003', 'Terminal Technique', 'Département Technique', '192.168.1.103', 80, 7660, '192.168.1.100', 'admin', 'EHomeKey123', 'DS-K1T804BEF', 'V2.3.4', 'HK20240315003', 'offline', current_time - timedelta(hours=2), current_time - timedelta(hours=2), None, None, 0, False, '{"timezone": "Africa/Lubumbashi", "auto_sync": false}', 'admin'),
    ('TERM004', 'Terminal Accueil', 'Accueil Principal', '192.168.1.104', 80, 7660, '192.168.1.100', 'admin', 'EHomeKey123', 'DS-K1T804BEF', 'V2.3.4', 'HK20240315004', 'online', current_time - timedelta(minutes=30), current_time - timedelta(minutes=30), 78, 52, 32, True, '{"timezone": "Africa/Lubumbashi", "auto_sync": true}', 'admin'),
    ('TERM005', 'Terminal Parking', 'Accès Parking', '192.168.1.105', 80, 7660, '192.168.1.100', 'admin', 'EHomeKey123', 'DS-K1T804BEF', 'V2.3.4', 'HK20240315005', 'maintenance', current_time - timedelta(hours=1), current_time - timedelta(hours=1), None, None, 0, False, '{"timezone": "Africa/Lubumbashi", "auto_sync": false}', 'admin')
]

cursor.executemany('''
    INSERT INTO biometric_terminals (
        id, name, location, ip, port, ehome_port, ehome_server_ip, ehome_device_account, ehome_key,
        device_model, firmware_version, serial_number, status, last_sync, last_seen, battery_level,
        storage_used, users_count, enabled, config, updated_by
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
''', terminals_data)

# Données de test pour les utilisateurs de terminaux
terminal_users_data = []
cursor.execute("SELECT id, matricule, nom, prenom FROM employees WHERE is_active = 1 LIMIT 30")
active_employees = cursor.fetchall()

for i, (emp_id, matricule, nom, prenom) in enumerate(active_employees):
    terminal_id = random.choice(['TERM001', 'TERM002', 'TERM004'])  # Seulement les terminaux online
    user_id = f"USER{str(i+1).zfill(3)}"
    employee_id = matricule
    user_name = f"{nom} {prenom}"
    access_level = random.choice(['user', 'user', 'user', 'admin']) if i < 5 else 'user'
    sync_status = random.choice(['synced', 'synced', 'pending', 'error']) if random.random() > 0.2 else 'synced'
    
    terminal_users_data.append((
        terminal_id, user_id, employee_id, user_name, None, None, None, None,
        access_level, current_time - timedelta(minutes=random.randint(5, 60)), sync_status, None
    ))

cursor.executemany('''
    INSERT INTO terminal_users (
        terminal_id, user_id, employee_id, user_name, fingerprint_template, face_template,
        card_id, pin_code, access_level, last_sync, sync_status, sync_error
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
''', terminal_users_data)

# Données de test pour les paramètres système
settings_data = [
    # Horaires de travail
    ('workHours', 'start_time', '08:00', 'time', 'Heure de début de travail', False, False, '{"min": "06:00", "max": "10:00"}'),
    ('workHours', 'end_time', '17:00', 'time', 'Heure de fin de travail', False, False, '{"min": "15:00", "max": "20:00"}'),
    ('workHours', 'break_duration', '60', 'integer', 'Durée de la pause déjeuner (minutes)', False, False, '{"min": 30, "max": 120}'),
    ('workHours', 'work_days', '[1, 2, 3, 4, 5]', 'array', 'Jours de travail (1=Lundi, 7=Dimanche)', False, False, '{"minItems": 1, "maxItems": 7}'),
    ('workHours', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire', False, False, None),
    
    # Paramètres de présence
    ('attendance', 'late_threshold', '15', 'integer', 'Seuil de retard (minutes)', False, False, '{"min": 0, "max": 60}'),
    ('attendance', 'absence_threshold', '60', 'integer', 'Seuil d\'absence (minutes)', False, False, '{"min": 30, "max": 240}'),
    ('attendance', 'auto_mark_absent', 'true', 'boolean', 'Marquer automatiquement absent après 16h', False, False, None),
    ('attendance', 'grace_period', '5', 'integer', 'Période de grâce (minutes)', False, False, '{"min": 0, "max": 15}'),
    
    # Paramètres biométriques
    ('biometric', 'sync_interval', '300', 'integer', 'Intervalle de synchronisation (secondes)', False, False, '{"min": 60, "max": 3600}'),
    ('biometric', 'max_retry_attempts', '3', 'integer', 'Nombre maximal de tentatives', False, False, '{"min": 1, "max": 10}'),
    ('biometric', 'template_timeout', '30', 'integer', 'Timeout pour les templates (secondes)', False, False, '{"min": 10, "max": 120}'),
    ('biometric', 'enable_face_recognition', 'true', 'boolean', 'Activer la reconnaissance faciale', False, False, None),
    ('biometric', 'enable_fingerprint', 'true', 'boolean', 'Activer les empreintes digitales', False, False, None),
    
    # Notifications
    ('notifications', 'email_enabled', 'true', 'boolean', 'Activer les notifications email', False, False, None),
    ('notifications', 'sms_enabled', 'false', 'boolean', 'Activer les notifications SMS', False, False, None),
    ('notifications', 'late_notification', 'true', 'boolean', 'Notifier les retards', False, False, None),
    ('notifications', 'absence_notification', 'true', 'boolean', 'Notifier les absences', False, False, None),
    
    # Administration
    ('admin', 'session_timeout', '480', 'integer', 'Timeout de session (minutes)', False, False, '{"min": 30, "max": 1440}'),
    ('admin', 'max_login_attempts', '5', 'integer', 'Nombre maximal de tentatives de connexion', False, False, '{"min": 3, "max": 10}'),
    ('admin', 'password_min_length', '8', 'integer', 'Longueur minimale du mot de passe', False, False, '{"min": 6, "max": 20}'),
    ('admin', 'enable_2fa', 'false', 'boolean', 'Activer l\'authentification 2 facteurs', False, False, None),
    
    # Système
    ('system', 'debug_mode', 'false', 'boolean', 'Mode debug', False, False, None),
    ('system', 'log_level', 'INFO', 'string', 'Niveau de logs', False, False, '{"enum": ["DEBUG", "INFO", "WARNING", "ERROR"]}'),
    ('system', 'backup_enabled', 'true', 'boolean', 'Activer les sauvegardes automatiques', False, False, None),
    ('system', 'backup_frequency', 'daily', 'string', 'Fréquence des sauvegardes', False, False, '{"enum": ["hourly", "daily", "weekly"]}')
]

cursor.executemany('''
    INSERT INTO system_settings (
        category, key_name, value, data_type, description, is_encrypted, is_readonly, validation_rules
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
''', settings_data)

# Données de test pour les pointages
attendances_data = []
cursor.execute("SELECT id FROM agents LIMIT 20")
agents_ids = [row[0] for row in cursor.fetchall()]

for i in range(100):  # 100 enregistrements de pointage
    agent_uuid = random.choice(agents_ids)
    date_pointage = current_time - timedelta(days=random.randint(0, 30))
    time_in = f"{random.randint(7, 9):02d}:{random.randint(0, 59):02d}"
    time_out = f"{random.randint(16, 19):02d}:{random.randint(0, 59):02d}" if random.random() > 0.1 else None
    status = random.choice(['present', 'present', 'present', 'late', 'absent'])
    work_duration = random.randint(6, 10) * 60 if time_out else None  # en minutes
    late_duration = random.randint(5, 45) if status == 'late' else 0
    device_id = random.choice(['TERM001', 'TERM002', 'TERM004'])
    verification_method = random.choice(['fingerprint', 'face', 'card', 'pin'])
    sync_status = random.choice(['synced', 'synced', 'pending'])
    timestamp_kinyumba = date_pointage.replace(hour=int(time_in.split(':')[0]), minute=int(time_in.split(':')[1]))
    
    attendances_data.append((
        agent_uuid, date_pointage, time_in, time_out, status, work_duration, late_duration,
        None, device_id, verification_method, sync_status, 'Africa/Lubumbashi',
        timestamp_kinyumba
    ))

cursor.executemany('''
    INSERT INTO attendances (
        agent_uuid, date, time_in, time_out, status, work_duration, late_duration,
        notes, device_id, verification_method, sync_status, timezone, timestamp_kinyumba
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
''', attendances_data)

# Validation de la création
print("\n📈 Validation des données créées :")

# Compter les enregistrements
tables_count = [
    ('employees', 'Employés'),
    ('agents', 'Agents (Production)'),
    ('admins', 'Administrateurs'),
    ('attendances', 'Pointages'),
    ('biometric_terminals', 'Terminaux biométriques'),
    ('terminal_users', 'Utilisateurs de terminaux'),
    ('system_settings', 'Paramètres système')
]

for table_name, display_name in tables_count:
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"  ✅ {display_name}: {count} enregistrements")

# Validation des contraintes
print("\n🔍 Validation des contraintes :")

# Vérifier les employés actifs
cursor.execute("SELECT COUNT(*) FROM employees WHERE is_active = 1")
active_employees_count = cursor.fetchone()[0]
print(f"  ✅ Employés actifs: {active_employees_count}")

# Vérifier les terminaux online
cursor.execute("SELECT COUNT(*) FROM biometric_terminals WHERE status = 'online' AND enabled = 1")
online_terminals_count = cursor.fetchone()[0]
print(f"  ✅ Terminaux online: {online_terminals_count}")

# Vérifier les pointages du jour
today = current_time.date()
cursor.execute("SELECT COUNT(*) FROM attendances WHERE DATE(date) = ?", (today,))
today_attendances_count = cursor.fetchone()[0]
print(f"  ✅ Pointages du jour: {today_attendances_count}")

# Commit des transactions
conn.commit()

print("\n🎉 Base de données SQLite créée avec succès !")
print(f"📁 Fichier: unigom_biometric_test.db")
total_records = 0
for table_name, _ in tables_count:
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    total_records += count
print(f"📊 Total: {total_records} enregistrements")

# Informations de connexion
print("\n🔑 Informations de connexion:")
print("  • Administrateurs:")
print("    - admin / admin123")
print("    - superviseur / super123")
print("    - rh_manager / rh2024")
print("    - tech_admin / tech2024")
print("    - audit_user / audit2024")

print("\n🌐 Terminaux biométriques configurés:")
cursor.execute("SELECT id, name, ip, status FROM biometric_terminals")
for terminal in cursor.fetchall():
    status_emoji = "🟢" if terminal[3] == 'online' else "🔴" if terminal[3] == 'offline' else "🟡"
    print(f"  {status_emoji} {terminal[0]} - {terminal[1]} ({terminal[2]}) - {terminal[3]}")

# Fermeture de la connexion
conn.close()

print("\n✅ Script terminé avec succès !")
