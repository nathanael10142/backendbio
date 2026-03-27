#!/usr/bin/env python3
"""
Script pour ajouter la colonne matricule manquante à la table employees
"""

import sqlite3

def fix_employees_table():
    """Ajouter la colonne matricule à la table employees"""
    
    db_path = 'test_local_v2.db'
    
    # Connexion à la base de données
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Ajouter la colonne matricule si elle n'existe pas
        cursor.execute("ALTER TABLE employees ADD COLUMN matricule TEXT")
        print("✅ Colonne matricule ajoutée")
        
        # Mettre à jour les employés existants avec des matricules basés sur biometric_id
        cursor.execute('''
            UPDATE employees 
            SET matricule = biometric_id 
            WHERE matricule IS NULL AND biometric_id IS NOT NULL
        ''')
        print("✅ Matricules mis à jour")
        
        # Vérifier
        cursor.execute("SELECT id, name, biometric_id, matricule FROM employees")
        employees = cursor.fetchall()
        
        print("\n📋 Employés mis à jour:")
        for emp in employees:
            print(f"  ID: {emp[0]}, Nom: {emp[1]}, Biometric ID: {emp[2]}, Matricule: {emp[3]}")
        
        conn.commit()
        print("\n🎉 Table employees corrigée avec succès!")
        
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("ℹ️ Colonne matricule existe déjà")
        else:
            print(f"❌ Erreur: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("🔧 Correction de la table employees...")
    fix_employees_table()
