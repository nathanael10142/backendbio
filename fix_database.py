#!/usr/bin/env python3
"""
Script final pour corriger la base de données UNIGOM
"""

import sqlite3
import hashlib
from datetime import datetime

def fix_database():
    conn = sqlite3.connect('test_local.db')
    cursor = conn.cursor()
    
    # Vider les tables existantes
    cursor.execute("DELETE FROM agents")
    cursor.execute("DELETE FROM employees")
    
    # Insérer agents avec le bon nombre de colonnes (31)
    agents = [
        ('emp-001', 'EMP001', 'Mukendi', 'Kalala', 'Jean', 'M', datetime.now(), 'Lubumbashi', 'Congolaise', 
         'Haut-Katanga', 'Lubumbashi', 'Av. Kasa-Vubu 123', '+243812345678', 'jean.mukendi@unigom.cd', 
         'célibataire', None, 'actif', 1, 1, 1, 1, None, 'permanent', 'temps plein', datetime.now(), 
         None, None, 0, 'Informatique', 'Développement', 'confirmé'),
        ('emp-002', 'EMP002', 'Kabeya', 'Tshibanda', 'Marie', 'F', datetime.now(), 'Lubumbashi', 'Congolaise', 
         'Haut-Katanga', 'Lubumbashi', 'Av. Lumumba 456', '+243812345679', 'marie.kabeya@unigom.cd', 
         'marié(e)', None, 'actif', 2, 2, 2, 2, None, 'permanent', 'temps plein', datetime.now(), 
         None, None, 1, 'RH', 'Administration', 'confirmé'),
        ('emp-003', 'EMP003', 'Mutombo', 'Kasongo', 'Pierre', 'M', datetime.now(), 'Likasi', 'Congolaise', 
         'Haut-Katanga', 'Likasi', 'Av. Mzee 789', '+243812345680', 'pierre.mutombo@unigom.cd', 
         'marié(e)', None, 'actif', 3, 3, 3, 3, None, 'contractuel', 'temps plein', datetime.now(), 
         None, None, 2, 'Finance', 'Comptabilité', 'confirmé'),
        ('emp-004', 'EMP004', 'Ntumba', 'Lukoki', 'Sophie', 'F', datetime.now(), 'Kolwezi', 'Congolaise', 
         'Lualaba', 'Kolwezi', 'Av. Indépendance 321', '+243812345681', 'sophie.ntumba@unigom.cd', 
         'célibataire', None, 'actif', 4, 4, 4, 4, None, 'permanent', 'temps plein', datetime.now(), 
         None, None, 0, 'Logistique', 'Gestion', 'confirmé'),
        ('emp-005', 'EMP005', 'Mbuyu', 'Kabongo', 'Thomas', 'M', datetime.now(), 'Lubumbashi', 'Congolaise', 
         'Haut-Katanga', 'Lubumbashi', 'Av. 10 Juin 654', '+243812345682', 'thomas.mbuyu@unigom.cd', 
         'marié(e)', None, 'actif', 5, 5, 5, 5, None, 'stagiaire', 'temps partiel', datetime.now(), 
         None, None, 1, 'Informatique', 'Support', 'en attente')
    ]
    
    cursor.executemany('''
        INSERT INTO agents (
            id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite,
            provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo,
            statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative,
            typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale,
            domaineEtude, domaineRecherche, isConfirmed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', agents)
    
    # Insérer employees avec le bon nombre de colonnes (34)
    employees = []
    for agent in agents:
        now = datetime.now()
        employees.append((
            agent[0], agent[1], agent[2], agent[3], agent[4], agent[5], '1990-01-15', agent[7], agent[8],
            agent[9], agent[10], agent[11], agent[12], agent[13], agent[14], agent[15], agent[16],
            agent[17], agent[18], agent[19], agent[20], agent[21], agent[22], agent[23], '2020-01-15',
            agent[26] if agent[26] else 'CNAS001', agent[27] if agent[27] else 'ACTE001', agent[28], agent[29], agent[30],
            1, now, now
        ))
    
    cursor.executemany('''
        INSERT INTO employees (
            id, matricule, nom, postnom, prenom, sexe, dateNaissance, lieuNaissance, nationalite,
            provinceOrigine, villeResidence, adresseComplete, telephone, email, etatCivil, photo,
            statut, posteId, gradeId, categorieId, affectationId, chefId, situationAdministrative,
            typeAgent, dateEmbauche, numCnas, numeroActeEngagement, situationFamiliale,
            domaineEtude, domaineRecherche, isConfirmed, is_active, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', employees)
    
    conn.commit()
    print(f"✅ {len(agents)} agents et {len(employees)} employés insérés")
    
    # Vérifier
    cursor.execute("SELECT COUNT(*) FROM agents")
    print(f"✅ Total agents: {cursor.fetchone()[0]}")
    cursor.execute("SELECT COUNT(*) FROM employees") 
    print(f"✅ Total employees: {cursor.fetchone()[0]}")
    
    conn.close()

if __name__ == "__main__":
    fix_database()
