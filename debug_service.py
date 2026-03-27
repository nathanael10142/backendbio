#!/usr/bin/env python3
"""
DÉBOGAGE DU SERVICE D'ABSENCES
Vérification pourquoi les données ne sont pas insérées malgré les logs
"""

import sqlite3
from datetime import datetime

def main():
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()
    
    print('🔍 DÉBOGAGE SERVICE ABSENCES')
    print('=' * 50)
    
    # 1. Vérifier si le service fonctionne réellement
    print('📊 État actuel de la base:')
    cursor.execute('SELECT COUNT(*) FROM attendances')
    total_count = cursor.fetchone()[0]
    print(f'   • Total enregistrements: {total_count}')
    
    # 2. Vérifier les dernières insertions
    cursor.execute('''
        SELECT agent_uuid, date, time_in, status, created_at 
        FROM attendances 
        ORDER BY created_at DESC 
        LIMIT 5
    ''')
    recent = cursor.fetchall()
    
    if recent:
        print(f'   • Derniers enregistrements:')
        for agent_uuid, date, time_in, status, created_at in recent:
            print(f'     - {agent_uuid} | {date} | {time_in} | {status} | {created_at}')
    else:
        print('   • Aucun enregistrement trouvé')
    
    # 3. Vérifier la configuration du service
    print(f'\n⚙️ Configuration service:')
    cursor.execute('SELECT key_name, value FROM system_settings WHERE category = "attendance"')
    settings = dict(cursor.fetchall())
    
    for key, value in settings.items():
        print(f'   • {key}: {value}')
    
    # 4. Vérifier les employés actifs
    cursor.execute('SELECT COUNT(*) FROM agents')
    emp_count = cursor.fetchone()[0]
    print(f'\n👥 Employés disponibles: {emp_count}')
    
    # 5. Simuler manuellement une insertion pour tester
    print(f'\n🧪 Test d\'insertion manuelle:')
    
    # Récupérer un employé test
    cursor.execute('SELECT id, nom, postnom FROM agents LIMIT 1')
    employee = cursor.fetchone()
    
    if employee:
        emp_id, nom, postnom = employee
        today = datetime.now().strftime('%Y-%m-%d')
        current_time = datetime.now()
        
        print(f'   • Employé test: {nom} {postnom} (ID: {emp_id})')
        
        # Vérifier si déjà enregistré
        cursor.execute('SELECT id FROM attendances WHERE agent_uuid = ? AND date = ?', 
                      (str(emp_id), today))
        existing = cursor.fetchone()
        
        if not existing:
            # Insérer manuellement
            cursor.execute('''
                INSERT INTO attendances 
                (agent_uuid, date, time_in, status, timestamp_kinyumba, notes, device_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (str(emp_id), today, '08:00', 'absent', current_time, 
                  'TEST MANUAL DEBUG', 'DEBUG_SYSTEM', current_time, current_time))
            
            db.commit()
            print('   ✅ Insertion manuelle réussie')
        else:
            print('   ⏭️  Déjà enregistré aujourd\'hui')
    
    # 6. Vérifier après insertion manuelle
    cursor.execute('SELECT COUNT(*) FROM attendances')
    new_total = cursor.fetchone()[0]
    
    print(f'\n📊 Résultat après test:')
    print(f'   • Total avant: {total_count}')
    print(f'   • Total après: {new_total}')
    print(f'   • Différence: {new_total - total_count}')
    
    # 7. Diagnostic du problème
    print(f'\n🔎 DIAGNOSTIC:')
    if new_total > total_count:
        print('   ✅ L\'insertion manuelle fonctionne - problème dans le service automatique')
        print('   💡 Le service génère des logs mais n\'insère pas réellement')
    else:
        print('   ❌ Même l\'insertion manuelle échoue - problème de base de données')
    
    # 8. Suggestions
    print(f'\n💡 ACTIONS SUGGÉRÉES:')
    print('   1. Vérifier que le service d\'absences utilise la bonne base de données')
    print('   2. Vérifier les commits/rollbacks dans le service')
    print('   3. Redémarrer le service après le vidage de la base')
    print('   4. Vérifier les erreurs masquées dans les logs')
    
    db.close()

if __name__ == '__main__':
    main()
