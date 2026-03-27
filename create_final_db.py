#!/usr/bin/env python3
"""
Base de données finale et fonctionnelle pour UNIGOM Biométrie
"""

import sqlite3
import hashlib
from datetime import datetime

def create_final_db():
    conn = sqlite3.connect('test_local.db')
    cursor = conn.cursor()
    
    # Table admins
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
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
    
    # Table employees (structure exacte)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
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
    
    # Table agents (pour employee_mapping)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agents (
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
    
    # Table system_settings
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_settings (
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
    
    # Insertion des données
    admin_hash = hashlib.sha256('admin123'.encode()).hexdigest()
    cursor.execute('INSERT INTO admins (username, hashed_password, is_active) VALUES (?, ?, ?)', 
                   ('admin', admin_hash, True))
    
    # Données de test pour agents
    now = datetime.now()
    agents_data = [
        ('emp-001', 'EMP001', 'Mukendi', 'Kalala', 'Jean', 'M', now, 'Lubumbashi', 'Congolaise',
         'Haut-Katanga', 'Lubumbashi', 'Av. Kasa-Vubu 123', '+243812345678', 'jean.mukendi@unigom.cd',
         'célibataire', None, 'actif', 1, 1, 1, 1, None, 'permanent', 'temps plein', now,
         'CNAS001', 'ACTE001', 0, 'Informatique', 'Développement', 'confirmé'),
        ('emp-002', 'EMP002', 'Kabeya', 'Tshibanda', 'Marie', 'F', now, 'Lubumbashi', 'Congolaise',
         'Haut-Katanga', 'Lubumbashi', 'Av. Lumumba 456', '+243812345679', 'marie.kabeya@unigom.cd',
         'marié(e)', None, 'actif', 2, 2, 2, 2, None, 'permanent', 'temps plein', now,
         'CNAS002', 'ACTE002', 1, 'RH', 'Administration', 'confirmé'),
        ('emp-003', 'EMP003', 'Mutombo', 'Kasongo', 'Pierre', 'M', now, 'Likasi', 'Congolaise',
         'Haut-Katanga', 'Likasi', 'Av. Mzee 789', '+243812345680', 'pierre.mutombo@unigom.cd',
         'marié(e)', None, 'actif', 3, 3, 3, 3, None, 'contractuel', 'temps plein', now,
         'CNAS003', 'ACTE003', 2, 'Finance', 'Comptabilité', 'confirmé'),
        ('emp-004', 'EMP004', 'Ntumba', 'Lukoki', 'Sophie', 'F', now, 'Kolwezi', 'Congolaise',
         'Lualaba', 'Kolwezi', 'Av. Indépendance 321', '+243812345681', 'sophie.ntumba@unigom.cd',
         'célibataire', None, 'actif', 4, 4, 4, 4, None, 'permanent', 'temps plein', now,
         'CNAS004', 'ACTE004', 0, 'Logistique', 'Gestion', 'confirmé'),
        ('emp-005', 'EMP005', 'Mbuyu', 'Kabongo', 'Thomas', 'M', now, 'Lubumbashi', 'Congolaise',
         'Haut-Katanga', 'Lubumbashi', 'Av. 10 Juin 654', '+243812345682', 'thomas.mbuyu@unigom.cd',
         'marié(e)', None, 'actif', 5, 5, 5, 5, None, 'stagiaire', 'temps partiel', now,
         'CNAS005', 'ACTE005', 1, 'Informatique', 'Support', 'en attente')
    ]
    
    cursor.executemany('''
        INSERT INTO agents (
            id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite,
            provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo,
            statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative,
            typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale,
            domaineEtude, domaineRecherche, isConfirmed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', agents_data)
    
    # Données de test pour employees
    employees_data = []
    for agent in agents_data:
        now = datetime.now()
        employees_data.append((
            agent[0], agent[1], agent[2], agent[3], agent[4], agent[5], '1990-01-15', agent[7], agent[8],
            agent[9], agent[10], agent[11], agent[12], agent[13], agent[14], agent[15], agent[16],
            agent[17], agent[18], agent[19], agent[20], agent[21], agent[22], agent[23], '2020-01-15',
            agent[26], agent[27], agent[28], agent[29], agent[30], 1, now, now
        ))
    
    # Utiliser les données directement pour éviter les problèmes
    cursor.execute('''
        INSERT INTO employees VALUES 
        ('emp-001', 'EMP001', 'Mukendi', 'Kalala', 'Jean', 'M', '1990-01-15', 'Lubumbashi', 'Congolaise',
         'Haut-Katanga', 'Lubumbashi', 'Av. Kasa-Vubu 123', '+243812345678', 'jean.mukendi@unigom.cd',
         'célibataire', None, 'actif', 1, 1, 1, 1, None, 'permanent', 'temps plein', '2020-01-15',
         'CNAS001', 'ACTE001', 0, 'Informatique', 'Développement', 'confirmé', 1, ?, ?)
    ''', (now, now))
    
    cursor.execute('''
        INSERT INTO employees VALUES 
        ('emp-002', 'EMP002', 'Kabeya', 'Tshibanda', 'Marie', 'F', '1992-05-20', 'Lubumbashi', 'Congolaise',
         'Haut-Katanga', 'Lubumbashi', 'Av. Lumumba 456', '+243812345679', 'marie.kabeya@unigom.cd',
         'marié(e)', None, 'actif', 2, 2, 2, 2, None, 'permanent', 'temps plein', '2019-03-10',
         'CNAS002', 'ACTE002', 1, 'RH', 'Administration', 'confirmé', 1, ?, ?)
    ''', (now, now))
    
    cursor.execute('''
        INSERT INTO employees VALUES 
        ('emp-003', 'EMP003', 'Mutombo', 'Kasongo', 'Pierre', 'M', '1988-11-30', 'Likasi', 'Congolaise',
         'Haut-Katanga', 'Likasi', 'Av. Mzee 789', '+243812345680', 'pierre.mutombo@unigom.cd',
         'marié(e)', None, 'actif', 3, 3, 3, 3, None, 'contractuel', 'temps plein', '2021-06-01',
         'CNAS003', 'ACTE003', 2, 'Finance', 'Comptabilité', 'confirmé', 1, ?, ?)
    ''', (now, now))
    
    cursor.execute('''
        INSERT INTO employees VALUES 
        ('emp-004', 'EMP004', 'Ntumba', 'Lukoki', 'Sophie', 'F', '1995-08-12', 'Kolwezi', 'Congolaise',
         'Lualaba', 'Kolwezi', 'Av. Indépendance 321', '+243812345681', 'sophie.ntumba@unigom.cd',
         'célibataire', None, 'actif', 4, 4, 4, 4, None, 'permanent', 'temps plein', '2022-02-15',
         'CNAS004', 'ACTE004', 0, 'Logistique', 'Gestion', 'confirmé', 1, ?, ?)
    ''', (now, now))
    
    cursor.execute('''
        INSERT INTO employees VALUES 
        ('emp-005', 'EMP005', 'Mbuyu', 'Kabongo', 'Thomas', 'M', '1991-03-25', 'Lubumbashi', 'Congolaise',
         'Haut-Katanga', 'Lubumbashi', 'Av. 10 Juin 654', '+243812345682', 'thomas.mbuyu@unigom.cd',
         'marié(e)', None, 'actif', 5, 5, 5, 5, None, 'stagiaire', 'temps partiel', '2023-09-01',
         'CNAS005', 'ACTE005', 1, 'Informatique', 'Support', 'en attente', 1, ?, ?)
    ''', (now, now))
    
    # Paramètres système
    settings = [
        ('system', 'jwt_secret_key', 'your-secret-key-here', 'string', 'JWT secret key', 0, 0, None),
        ('system', 'jwt_algorithm', 'HS256', 'string', 'JWT algorithm', 0, 0, None),
        ('system', 'jwt_expire_minutes', '30', 'integer', 'JWT expiration in minutes', 0, 0, None),
        ('system', 'company_name', 'UNIGOM Biométrie', 'string', 'Nom de lentreprise', 0, 0, None),
        ('system', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire', 0, 0, None)
    ]
    
    cursor.executemany('INSERT INTO system_settings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', settings)
    
    conn.commit()
    
    # Vérification
    print('✅ Base de données créée avec succès!')
    print(f'✅ Agents: {cursor.execute("SELECT COUNT(*) FROM agents").fetchone()[0]}')
    print(f'✅ Employees: {cursor.execute("SELECT COUNT(*) FROM employees").fetchone()[0]}')
    print(f'✅ Settings: {cursor.execute("SELECT COUNT(*) FROM system_settings").fetchone()[0]}')
    
    conn.close()

if __name__ == '__main__':
    create_final_db()
