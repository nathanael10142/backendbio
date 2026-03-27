#!/usr/bin/env python3
"""
INSERTION MANUELLE DES ABSENCES POUR TEST
Force l'insertion des 50 employés comme absent pour tester le frontend
"""

import sqlite3
from datetime import datetime

def main():
    print('🔧 INSERTION MANUELLE DES ABSENCES')
    print('=' * 50)
    
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()
    
    # État avant
    cursor.execute('SELECT COUNT(*) FROM attendances')
    before_count = cursor.fetchone()[0]
    print(f'📊 Avant insertion: {before_count} enregistrements')
    
    # Récupérer tous les employés
    cursor.execute('SELECT id, nom, postnom FROM agents')
    employees = cursor.fetchall()
    
    today = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now()
    
    print(f'👥 Traitement de {len(employees)} employés pour le {today}')
    
    inserted = 0
    skipped = 0
    
    for emp_id, nom, postnom in employees:
        # Vérifier si déjà enregistré aujourd'hui
        cursor.execute('SELECT id FROM attendances WHERE agent_uuid = ? AND date = ?', 
                      (str(emp_id), today))
        existing = cursor.fetchone()
        
        if not existing:
            # Insérer comme absent
            cursor.execute('''
                INSERT INTO attendances 
                (agent_uuid, date, time_in, status, timestamp_kinyumba, notes, device_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (str(emp_id), today, '08:00', 'absent', current_time, 
                  'Auto-généré - Absence du jour', 'SYSTEM_ABSENCE', current_time, current_time))
            
            inserted += 1
            print(f'   ✅ {nom} {postnom} - Absent')
        else:
            skipped += 1
            print(f'   ⏭️  {nom} {postnom} - Déjà enregistré')
    
    # Valider toutes les insertions
    db.commit()
    
    # État après
    cursor.execute('SELECT COUNT(*) FROM attendances')
    after_count = cursor.fetchone()[0]
    
    cursor.execute('SELECT status, COUNT(*) FROM attendances GROUP BY status')
    stats = dict(cursor.fetchall())
    
    print(f'\n🎯 RÉSULTATS:')
    print(f'   • Insertions réussies: {inserted}')
    print(f'   • Déjà existants: {skipped}')
    print(f'   • Total avant: {before_count}')
    print(f'   • Total après: {after_count}')
    print(f'   • Distribution: {stats}')
    
    # Afficher les 5 derniers
    cursor.execute('''
        SELECT agent_uuid, date, time_in, status, notes, created_at
        FROM attendances 
        ORDER BY created_at DESC 
        LIMIT 5
    ''')
    
    latest = cursor.fetchall()
    print(f'\n📋 5 derniers enregistrements:')
    for agent_uuid, date, time_in, status, notes, created_at in latest:
        time_str = created_at.strftime('%H:%M:%S')
        print(f'   • {time_str} | {agent_uuid} | {time_in} | {status} | {notes}')
    
    db.close()
    
    print(f'\n✅ FRONTEND PRÊT:')
    print(f'   • Actualisez la page pour voir {after_count} employés')
    print(f'   • Statut "Absent" pour tous les employés du jour')
    print(f'   • Test immédiat de l\'interface validé')

if __name__ == '__main__':
    main()
