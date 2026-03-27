#!/usr/bin/env python3
"""
Script pour ajouter toutes les colonnes manquantes à la table employees
"""

import sqlite3
from datetime import datetime

def complete_employees_table():
    """Ajouter toutes les colonnes manquantes au modèle Employee"""
    
    db_path = 'test_local_v2.db'
    
    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Liste des colonnes manquantes avec leurs valeurs par défaut
    columns_to_add = [
        ("nom", "TEXT", "name"),
        ("postnom", "TEXT", "NULL"),
        ("prenom", "TEXT", "NULL"), 
        ("sexe", "TEXT", "'M'"),
        ("dateNaissance", "TEXT", "'2000-01-01'"),
        ("lieuNaissance", "TEXT", "'Lubumbashi'"),
        ("nationalite", "TEXT", "'Congolaise'"),
        ("provinceOrigine", "TEXT", "'Haut-Katanga'"),
        ("villeResidence", "TEXT", "'Lubumbashi'"),
        ("adresseComplete", "TEXT", "'Adresse par défaut'"),
        ("telephone", "TEXT", "NULL"),
        ("etatCivil", "TEXT", "'Célibataire'"),
        ("photo", "TEXT", "NULL"),
        ("statut", "TEXT", "'actif'"),
        ("posteId", "INTEGER", "1"),
        ("gradeId", "INTEGER", "1"),
        ("categorieId", "INTEGER", "1"),
        ("affectationId", "INTEGER", "1"),
        ("chefId", "TEXT", "NULL"),
        ("situationAdministrative", "TEXT", "'permanent'"),
        ("typeAgent", "TEXT", "'temps plein'"),
        ("dateEmbauche", "TEXT", "'2023-01-01'"),
        ("numCnas", "TEXT", "NULL"),
        ("numeroActeEngagement", "TEXT", "'ACTE001'"),
        ("situationFamiliale", "INTEGER", "0"),
        ("domaineEtude", "TEXT", "'Informatique'"),
        ("domaineRecherche", "TEXT", "'Informatique'"),
        ("isConfirmed", "TEXT", "'confirmé'"),
        ("created_at", "DATETIME", "datetime('now')"),
        ("updated_at", "DATETIME", "datetime('now')")
    ]
    
    print("🔧 Ajout des colonnes manquantes à la table employees...")
    
    for col_name, col_type, default_value in columns_to_add:
        try:
            # Essayer d'ajouter la colonne
            cursor.execute(f"ALTER TABLE employees ADD COLUMN {col_name} {col_type}")
            print(f"✅ Colonne {col_name} ajoutée")
            
            # Mettre à jour les enregistrements existants avec la valeur par défaut
            if default_value.startswith("'") or default_value.isdigit():
                cursor.execute(f"UPDATE employees SET {col_name} = {default_value} WHERE {col_name} IS NULL")
            else:
                cursor.execute(f"UPDATE employees SET {col_name} = {default_value} WHERE {col_name} IS NULL")
            print(f"✅ Valeurs par défaut pour {col_name} mises à jour")
            
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"ℹ️ Colonne {col_name} existe déjà")
            else:
                print(f"❌ Erreur ajout colonne {col_name}: {e}")
    
    # Mettre à jour les colonnes existantes avec des données cohérentes
    updates = [
        ("UPDATE employees SET nom = name WHERE nom IS NULL OR nom = ''"),
        ("UPDATE employees SET email = email WHERE email IS NULL OR email = ''"),
        ("UPDATE employees SET position = COALESCE(position, 'Employé') WHERE position IS NULL OR position = ''"),
        ("UPDATE employees SET department = COALESCE(department, 'IT') WHERE department IS NULL OR department = ''"),
        ("UPDATE employees SET biometric_id = COALESCE(biometric_id, matricule) WHERE biometric_id IS NULL OR biometric_id = ''")
    ]
    
    for update in updates:
        try:
            cursor.execute(update)
            print(f"✅ Mise à jour: {update[:50]}...")
        except Exception as e:
            print(f"⚠️ Erreur mise à jour: {e}")
    
    # Vérification finale
    cursor.execute("PRAGMA table_info(employees)")
    columns = cursor.fetchall()
    
    print(f"\n📋 Structure finale de la table employees ({len(columns)} colonnes):")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # Vérification des données
    cursor.execute("SELECT id, name, matricule, biometric_id, position, department FROM employees LIMIT 5")
    employees = cursor.fetchall()
    
    print(f"\n👥 Aperçu des employés:")
    for emp in employees:
        print(f"  ID: {emp[0]}, Nom: {emp[1]}, Matricule: {emp[2]}, Biometric: {emp[3]}, Poste: {emp[4]}, Dept: {emp[5]}")
    
    conn.commit()
    conn.close()
    
    print("\n🎉 Table employees complétée avec succès!")
    print("🎯 L'endpoint /employees devrait maintenant fonctionner!")

if __name__ == "__main__":
    complete_employees_table()
