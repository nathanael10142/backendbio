#!/usr/bin/env python3
"""
Script de compatibilité pour adapter la base SQLite aux modèles existants
Ajoute les colonnes manquantes et les vues nécessaires pour la compatibilité
"""

import sqlite3
from datetime import datetime

def fix_database_compatibility():
    """Ajouter les colonnes et vues pour la compatibilité avec les modèles existants"""
    
    db_path = 'unigom_biometric_test.db'
    
    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("🔧 Ajout de la compatibilité avec les modèles existants...")
    
    # 1. Ajouter la colonne 'name' manquante si elle n'existe pas
    try:
        cursor.execute("ALTER TABLE employees ADD COLUMN name TEXT")
        print("✅ Colonne 'name' ajoutée à la table employees")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("ℹ️ La colonne 'name' existe déjà")
        else:
            print(f"⚠️ Erreur ajout colonne 'name': {e}")
    
    # 2. Mettre à jour la colonne 'name' avec les noms complets
    cursor.execute("""
        UPDATE employees 
        SET name = CASE 
            WHEN postnom IS NOT NULL AND prenom IS NOT NULL 
            THEN nom || ' ' || prenom || ' ' || postnom
            WHEN prenom IS NOT NULL 
            THEN nom || ' ' || prenom
            ELSE nom
        END
        WHERE name IS NULL OR name = ''
    """)
    
    updated_count = cursor.rowcount
    print(f"✅ {updated_count} employés mis à jour avec le nom complet")
    
    # 3. Ajouter les colonnes manquantes pour la compatibilité complète
    compatibility_columns = [
        # Colonnes manquantes dans employees
        ("employees", "biometric_id", "TEXT", "matricule"),  # 🔥 CRUCIAL: biometric_id attendu par le backend
        ("employees", "position", "TEXT", "posteId"),
        ("employees", "department", "TEXT", "affectationId"),
        ("employees", "phone", "TEXT", "telephone"),
        
        # Colonnes pour la production
        ("agents", "position", "TEXT", "posteId"),
        ("agents", "department", "TEXT", "affectationId"),
        ("agents", "phone", "TEXT", "telephone"),
    ]
    
    for table, column, data_type, reference in compatibility_columns:
        try:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {data_type}")
            print(f"✅ Colonne '{column}' ajoutée à la table {table}")
            
            # Mettre à jour avec les valeurs de référence
            if reference:
                cursor.execute(f"UPDATE {table} SET {column} = CAST({reference} AS TEXT) WHERE {column} IS NULL")
                print(f"✅ Colonne '{column}' mise à jour avec {reference}")
                
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"ℹ️ La colonne '{column}' existe déjà dans {table}")
            else:
                print(f"⚠️ Erreur ajout colonne '{column}' dans {table}: {e}")
    
    # 4. Mettre à jour la colonne biometric_id avec les matricules
    try:
        cursor.execute("UPDATE employees SET biometric_id = matricule WHERE biometric_id IS NULL")
        updated_biometric = cursor.rowcount
        print(f"✅ {updated_biometric} employés mis à jour avec biometric_id = matricule")
    except sqlite3.OperationalError as e:
        print(f"⚠️ Erreur mise à jour biometric_id: {e}")

    # 5. Ajouter les colonnes manquantes dans attendances
    attendance_columns = [
        ("attendances", "full_name", "TEXT"),  # 🔥 CRUCIAL: full_name attendu par le dashboard
    ]
    
    for table, column, data_type in attendance_columns:
        try:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {data_type}")
            print(f"✅ Colonne '{column}' ajoutée à la table {table}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"ℹ️ La colonne '{column}' existe déjà dans {table}")
            else:
                print(f"⚠️ Erreur ajout colonne '{column}' dans {table}: {e}")

    # 6. Mettre à jour full_name avec les noms des employés
    try:
        cursor.execute("""
            UPDATE attendances 
            SET full_name = (
                SELECT COALESCE(e.name, e.nom || ' ' || COALESCE(e.prenom, '') || ' ' || COALESCE(e.postnom, ''))
                FROM employees e 
                WHERE e.matricule = attendances.agent_uuid
            )
            WHERE full_name IS NULL AND agent_uuid IS NOT NULL
        """)
        updated_full_name = cursor.rowcount
        print(f"✅ {updated_full_name} enregistrements de présence mis à jour avec full_name")
    except sqlite3.OperationalError as e:
        print(f"⚠️ Erreur mise à jour full_name: {e}")

    # 7. Créer une vue pour la compatibilité avec les anciens modèles
    try:
        cursor.execute("DROP VIEW IF EXISTS employees_view")
        cursor.execute("""
            CREATE VIEW employees_view AS
            SELECT 
                id,
                COALESCE(name, nom) as name,
                COALESCE(biometric_id, matricule) as biometric_id,
                COALESCE(position, CAST(posteId AS TEXT)) as position,
                is_active,
                COALESCE(department, CAST(affectationId AS TEXT)) as department,
                email,
                COALESCE(phone, telephone) as phone,
                matricule,
                nom,
                postnom,
                prenom,
                sexe,
                dateNaissance,
                lieuNaissance,
                nationalite,
                provinceOrigine,
                villeResidence,
                adresseComplete,
                telephone,
                etatCivil,
                photo,
                statut,
                posteId,
                gradeId,
                categorieId,
                affectationId,
                chefId,
                situationAdministrative,
                typeAgent,
                dateEmbauche,
                numCnas,
                numeroActeEngagement,
                situationFamiliale,
                domaineEtude,
                domaineRecherche,
                isConfirmed,
                is_active,
                created_at,
                updated_at
            FROM employees
        """)
        print("✅ Vue 'employees_view' créée pour la compatibilité")
    except Exception as e:
        print(f"⚠️ Erreur création vue: {e}")
    
    # 5. Créer une vue pour les agents si nécessaire
    try:
        cursor.execute("DROP VIEW IF EXISTS agents_view")
        cursor.execute("""
            CREATE VIEW agents_view AS
            SELECT 
                id,
                COALESCE(name, nom || ' ' || COALESCE(prenom, '') || ' ' || COALESCE(postnom, '')) as name,
                matricule,
                nom,
                postnom,
                prenom,
                sexe,
                dateNaissance,
                lieuNaissance,
                nationalite,
                provinceOrigine,
                villeResidence,
                adresseComplete,
                COALESCE(phone, telephone) as phone,
                email,
                etatCivil,
                photo,
                statut,
                COALESCE(position, CAST(posteId AS TEXT)) as position,
                posteId,
                gradeId,
                categorieId,
                affectationId,
                COALESCE(department, CAST(affectationId AS TEXT)) as department,
                chefId,
                situationAdministrative,
                typeAgent,
                dateEmbauche,
                numCnas,
                numeroActeEngagement,
                situationFamiliale,
                domaineEtude,
                domaineRecherche,
                isConfirmed
            FROM agents
        """)
        print("✅ Vue 'agents_view' créée pour la compatibilité")
    except Exception as e:
        print(f"⚠️ Erreur création vue agents: {e}")
    
    # 6. Validation des données
    print("\n🔍 Validation des corrections...")
    
    # Vérifier les employés avec name
    cursor.execute("SELECT COUNT(*) FROM employees WHERE name IS NOT NULL AND name != ''")
    employees_with_name = cursor.fetchone()[0]
    print(f"✅ Employés avec nom complet: {employees_with_name}")
    
    # Vérifier les colonnes de compatibilité
    cursor.execute("PRAGMA table_info(employees)")
    columns = [row[1] for row in cursor.fetchall()]
    required_columns = ['name', 'position', 'department', 'phone']
    
    for col in required_columns:
        if col in columns:
            print(f"✅ Colonne '{col}' présente dans employees")
        else:
            print(f"❌ Colonne '{col}' manquante dans employees")
    
    # Commit des changements
    conn.commit()
    conn.close()
    
    print("\n🎉 Compatibilité établie avec succès !")
    print("📝 La base de données est maintenant compatible avec les modèles existants")
    
    return True

if __name__ == "__main__":
    print("🚀 Démarrage de la correction de compatibilité...")
    print("=" * 50)
    
    try:
        success = fix_database_compatibility()
        if success:
            print("\n✅ Base de données prête pour une utilisation avec le backend existant !")
        else:
            print("\n❌ Des problèmes subsistent")
    except Exception as e:
        print(f"\n❌ Erreur critique: {e}")
