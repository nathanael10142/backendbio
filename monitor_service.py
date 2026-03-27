#!/usr/bin/env python3
"""
MONITORING DU SERVICE AUTOMATIQUE EN TEMPS RÉEL
Surveille l'insertion des vraies données par le service
"""

import sqlite3
import time
from datetime import datetime

def main():
    print('🔍 MONITORING DU SERVICE AUTOMATIQUE')
    print('=' * 50)
    
    # État initial
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM attendances')
    initial_count = cursor.fetchone()[0]
    
    print(f'📊 État initial:')
    print(f'   • Enregistrements dans attendances: {initial_count}')
    print(f'   • Heure actuelle: {datetime.now().strftime("%H:%M:%S")}')
    print(f'   • Date: {datetime.now().strftime("%Y-%m-%d")}')
    
    print(f'\n⏳ Monitoring en temps réel (CTRL+C pour arrêter)...')
    
    try:
        last_count = initial_count
        while True:
            # Vérifier les nouveaux enregistrements
            cursor.execute('SELECT COUNT(*) FROM attendances')
            current_count = cursor.fetchone()[0]
            
            if current_count != last_count:
                new_records = current_count - last_count
                print(f'\n🆕 {new_records} nouveau(x) enregistrement(s) détecté(s)!')
                
                # Afficher les derniers enregistrements
                cursor.execute('''
                    SELECT agent_uuid, date, time_in, status, notes, created_at
                    FROM attendances 
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (new_records,))
                
                recent = cursor.fetchall()
                for agent_uuid, date, time_in, status, notes, created_at in recent:
                    time_str = created_at.strftime('%H:%M:%S')
                    print(f'   • {time_str} | {agent_uuid} | {time_in} | {status} | {notes or "Auto-généré"}')
                
                last_count = current_count
                
                # Statistiques
                cursor.execute('SELECT status, COUNT(*) FROM attendances GROUP BY status')
                stats = dict(cursor.fetchall())
                print(f'📊 Distribution: {stats}')
            
            time.sleep(5)  # Vérifier toutes les 5 secondes
            
    except KeyboardInterrupt:
        print(f'\n🛑 Monitoring arrêté')
        
        # État final
        cursor.execute('SELECT COUNT(*) FROM attendances')
        final_count = cursor.fetchone()[0]
        
        print(f'\n🎯 RÉSULTAT FINAL:')
        print(f'   • Enregistrements au début: {initial_count}')
        print(f'   • Enregistrements à la fin: {final_count}')
        print(f'   • Nouveaux enregistrements: {final_count - initial_count}')
        
        # Distribution finale
        cursor.execute('SELECT status, COUNT(*) FROM attendances GROUP BY status')
        final_stats = dict(cursor.fetchall())
        print(f'   • Distribution finale: {final_stats}')
        
        # Derniers enregistrements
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
            print(f'   • {time_str} | {agent_uuid} | {time_in} | {status} | {notes or "Auto-généré"}')
    
    db.close()

if __name__ == '__main__':
    main()
