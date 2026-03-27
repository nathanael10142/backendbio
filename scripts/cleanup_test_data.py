#!/usr/bin/env python3
"""
UNIGOM Biométrie - Nettoyage des données de test
Script pour supprimer les données de test et garder uniquement les vrais employés
"""

import sqlite3
import os
from datetime import datetime

# Chemin de la base de données SQLite
DB_PATH = "test_local.db"

def cleanup_test_data():
    """Nettoyer les données de test de la table attendances"""
    
    # Connexion à la base de données
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("🧹 Nettoyage des données de test...")
    
    # Supprimer les enregistrements de test (test-agent-*)
    cursor.execute("DELETE FROM attendances WHERE agent_uuid LIKE 'test-agent-%'")
    
    # Vérifier combien d'enregistrements ont été supprimés
    cursor.execute("SELECT COUNT(*) FROM attendances")
    remaining_count = cursor.fetchone()[0]
    
    print(f"✅ Données de test supprimées")
    print(f"📊 Enregistrements restants: {remaining_count}")
    
    # Afficher les enregistrements restants pour vérification
    print("\n🔍 Enregistrements restants:")
    cursor.execute("SELECT agent_uuid, status, time_in, time_out FROM attendances ORDER BY id")
    rows = cursor.fetchall()
    for row in rows:
        print(f"  Agent: {row[0]}, Status: {row[1]}, Time In: {row[2]}, Time Out: {row[3]}")
    
    # Valider les changements
    conn.commit()
    
    # Fermer la connexion
    conn.close()
    
    print(f"\n🎉 Nettoyage terminé!")

if __name__ == "__main__":
    cleanup_test_data()
