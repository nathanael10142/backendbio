#!/usr/bin/env python3
"""
UNIGOM Biométrie - Ajout d'employés et admin pour tests locaux
Script pour ajouter des employés avec IDs biométriques et un admin
"""

import sqlite3
import os
from datetime import datetime

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def add_employees_and_admin():
    """Ajouter des employés avec IDs biométriques et un admin"""
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("👥 Ajout des employés avec IDs biométriques...")
    
    # Employés avec IDs biométriques de 00000001 à 00000009 et informations réelles
    employees_data = [
        (1, 'emp-001', 'MAT2023001', 'Jean-Pierre Mbuyi Kalonji', 'Direction Générale', 'Directeur Administratif et Financier', 'jean-pierre.mbuyi@unigom.edu.cd', '+243812345678', '00000001', 'KINYUMBA'),
        (2, 'emp-002', 'MAT2023002', 'Marie-Chantal Tshibanda Mulumba', 'Ressources Humaines', 'Chef de Département Personnel', 'marie-chantal.tshibanda@unigom.edu.cd', '+243822345679', '00000002', 'KINYUMBA'),
        (3, 'emp-003', 'MAT2023003', 'Pierre-Joseph Kabeya Katumba', 'Faculté des Sciences', 'Professeur Titulaire Chimie', 'pierre-joseph.kabeya@unigom.edu.cd', '+243832345680', '00000003', 'KINYUMBA'),
        (4, 'emp-004', 'MAT2023004', 'Sophie Ilunga Nkula', 'Faculté de Médecine', 'Chef de Travaux Pratiques', 'sophie.ilunga@unigom.edu.cd', '+243842345681', '00000004', 'KINYUMBA'),
        (5, 'emp-005', 'MAT2023005', 'Jacques Mukendi Kanku', 'Faculté de Droit', 'Secrétaire Académique', 'jacques.mukendi@unigom.edu.cd', '+243852345682', '00000005', 'KINYUMBA'),
        (6, 'emp-006', 'MAT2023006', 'Cécile Kayembe Tshimanga', 'Bibliothèque Centrale', 'Bibliothécaire Principal', 'cecile.kayembe@unigom.edu.cd', '+243862345683', '00000006', 'KINYUMBA'),
        (7, 'emp-007', 'MAT2023007', 'Bernard Mwamba Tshibangu', 'Service Informatique', 'Administrateur Système', 'bernard.mwamba@unigom.edu.cd', '+243872345684', '00000007', 'KINYUMBA'),
        (8, 'emp-008', 'MAT2023008', 'Antoinette Kashala Mbuyi', 'Faculté des Lettres', 'Professeur Assistant Linguistique', 'antoinette.kashala@unigom.edu.cd', '+243882345685', '00000008', 'KINYUMBA'),
        (9, 'emp-009', 'MAT2023009', 'Joseph Mukalay Kalenga', 'Service Maintenance', 'Technicien Chef Équipements', 'joseph.mukalay@unigom.edu.cd', '+243892345686', '00000009', 'KINYUMBA'),
    ]
    
    # Insérer les employés (remplacer les existants)
    cursor.executemany('''
    INSERT OR REPLACE INTO employees 
    (id, uuid, matricule, name, department, position, email, phone, biometric_id, campus, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', [(emp[0], emp[1], emp[2], emp[3], emp[4], emp[5], emp[6], emp[7], emp[8], emp[9], datetime.now(), datetime.now()) for emp in employees_data])
    
    print(f"✅ {len(employees_data)} employés ajoutés avec IDs biométriques 00000001-00000009")
    
    # Créer ou mettre à jour la table employees avec campus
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
        campus VARCHAR(50) DEFAULT 'KINYUMBA',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Ajouter la colonne campus si elle n'existe pas
    try:
        cursor.execute("ALTER TABLE employees ADD COLUMN campus VARCHAR(50) DEFAULT 'KINYUMBA'")
    except sqlite3.OperationalError:
        pass  # La colonne existe déjà
    
    # Vérifier si la table admin_users existe, sinon la créer
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS admin_users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username VARCHAR(100) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        email VARCHAR(200),
        full_name VARCHAR(200),
        role VARCHAR(50) DEFAULT 'admin',
        is_active BOOLEAN DEFAULT 1,
        last_login DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Ajouter l'admin nathanaelbatera
    # Note: Dans un vrai système, le mot de passe serait hashé!
    # Pour les tests locaux, nous allons utiliser un hash simple
    import hashlib
    password = "nathanael1209ba"
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    admin_data = (
        'nathanaelbatera',           # username
        password_hash,                  # password hash (SHA256 pour les tests)
        'nathanael.batera@unigom.edu', # email
        'Nathanaël Batera',          # full_name
        'super_admin',                  # role
        1,                            # is_active
        datetime.now(),                # created_at
        datetime.now()                 # updated_at
    )
    
    cursor.execute('''
    INSERT OR REPLACE INTO admin_users 
    (username, password_hash, email, full_name, role, is_active, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', admin_data)
    
    print("✅ Admin ajouté: nathanaelbatera / nathanael1209ba")
    
    # Créer aussi une table users si elle n'existe pas (pour l'authentification)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username VARCHAR(100) UNIQUE NOT NULL,
        password VARCHAR(255) NOT NULL,
        email VARCHAR(200),
        role VARCHAR(50) DEFAULT 'user',
        is_active BOOLEAN DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Ajouter l'admin dans la table users aussi
    cursor.execute('''
    INSERT OR REPLACE INTO users 
    (username, password, email, role, is_active, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', ('nathanaelbatera', password_hash, 'nathanael.batera@unigom.edu', 'admin', 1, datetime.now(), datetime.now()))
    
    # Valider les changements
    conn.commit()
    
    # =====================================================
    # VÉRIFICATION
    # =====================================================
    
    print("\n🔍 Vérification des données ajoutées...")
    
    # Vérifier les employés
    cursor.execute("SELECT id, matricule, name, biometric_id FROM employees ORDER BY biometric_id")
    employees = cursor.fetchall()
    print(f"\n📋 Employés ({len(employees)}):")
    for emp in employees:
        print(f"  ID: {emp[0]}, Matricule: {emp[1]}, Nom: {emp[2]}, Biométrique: {emp[3]}")
    
    # Vérifier l'admin
    cursor.execute("SELECT username, email, full_name, role, is_active FROM admin_users WHERE username = 'nathanaelbatera'")
    admin = cursor.fetchone()
    if admin:
        print(f"\n👑 Admin trouvé:")
        print(f"  Username: {admin[0]}")
        print(f"  Email: {admin[1]}")
        print(f"  Nom complet: {admin[2]}")
        print(f"  Rôle: {admin[3]}")
        print(f"  Actif: {admin[4]}")
    
    # Vérifier aussi la table users
    cursor.execute("SELECT username, role FROM users WHERE username = 'nathanaelbatera'")
    user = cursor.fetchone()
    if user:
        print(f"\n✅ Utilisateur trouvé dans table users: {user[0]} ({user[1]})")
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Base de données mise à jour avec succès!")
    print("🔐 Identifiants de connexion:")
    print("   Username: nathanaelbatera")
    print("   Password: nathanael1209ba")
    print("👥 Employés disponibles pour tests biométriques: 00000001 à 00000009")

if __name__ == "__main__":
    add_employees_and_admin()
