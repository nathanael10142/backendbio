#!/usr/bin/env python3
"""
VIDAGE COMPLET DES PRÉSENCES/ABSENCES ET TEST DU SERVICE AUTOMATIQUE
Suppression de toutes les données et laissage du service gérer les vraies données
"""

import sqlite3
from datetime import datetime

def main():
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()
    
    print('🗑️ VIDAGE COMPLET DES PRÉSENCES/ABSENCES')
    print('=' * 50)
    
    # 1. Compter avant suppression
    cursor.execute('SELECT COUNT(*) FROM attendances')
    total_before = cursor.fetchone()[0]
    print(f'📊 Total enregistrements avant suppression: {total_before}')
    
    # 2. Afficher quelques enregistrements avant suppression
    cursor.execute('SELECT agent_uuid, date, time_in, status FROM attendances LIMIT 5')
    sample_before = cursor.fetchall()
    print(f'📋 Échantillon avant suppression:')
    for agent_uuid, date, time_in, status in sample_before:
        print(f'   • {agent_uuid} | {date} | {time_in} | {status}')
    
    # 3. Vider complètement la table attendances
    cursor.execute('DELETE FROM attendances')
    db.commit()
    
    # 4. Vérifier après suppression
    cursor.execute('SELECT COUNT(*) FROM attendances')
    total_after = cursor.fetchone()[0]
    print(f'\n🗑️ Total enregistrements après suppression: {total_after}')
    
    # 5. Afficher les paramètres actuels
    cursor.execute('SELECT key_name, value FROM system_settings WHERE category = "attendance"')
    settings = dict(cursor.fetchall())
    print(f'\n⚙️ Paramètres actuels:')
    for key, value in settings.items():
        print(f'   • {key}: {value}')
    
    # 6. Afficher les terminaux actifs
    cursor.execute('SELECT id, name, ip, enabled FROM biometric_terminals WHERE enabled = 1')
    terminals = cursor.fetchall()
    print(f'\n📡 Terminaux actifs ({len(terminals)}):')
    for term_id, name, ip, enabled in terminals:
        print(f'   • {term_id} | {name} | {ip}')
    
    # 7. Afficher les employés actifs
    cursor.execute('SELECT COUNT(*) FROM agents')
    total_employees = cursor.fetchone()[0]
    print(f'\n👥 Total employés dans la base: {total_employees}')
    
    # 8. Afficher l'heure actuelle pour le test
    current_time = datetime.now()
    current_hour = current_time.strftime('%H:%M')
    current_date = current_time.strftime('%Y-%m-%d')
    print(f'\n⏰ Heure actuelle: {current_hour}')
    print(f'📅 Date actuelle: {current_date}')
    
    # 9. Instructions pour le test
    print(f'\n🧪 TEST DU SERVICE AUTOMATIQUE:')
    print(f'   • Base de données vidée ✅')
    print(f'   • Service d\'absences va maintenant insérer les vraies données')
    print(f'   • Attendre 1-2 minutes pour voir les premiers enregistrements')
    print(f'   • Les employés non pointés seront marqués comme "absent"')
    print(f'   • Les événements biométriques seront traités en temps réel')
    
    print(f'\n🔍 POUR SURVEILLER LE TEST:')
    print(f'   • Exécuter: python check_attendance.py')
    print(f'   • Observer les logs du backend pour les événements HIK001/HIK002')
    print(f'   • Vérifier le frontend pour les statuts des employés')
    
    db.close()

if __name__ == '__main__':
    main()
