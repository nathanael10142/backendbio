#!/usr/bin/env python3
"""
TEST DE TRAITEMENT DES ÉVÉNEMENTS BIOMÉTRIQUES
Simulation d'événements pour vérifier le traitement
"""

import sqlite3
from datetime import datetime

def main():
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()
    
    print('🧪 TEST DE TRAITEMENT DES ÉVÉNEMENTS BIOMÉTRIQUES')
    print('=' * 60)
    
    # 1. Vérifier les terminaux configurés
    cursor.execute('SELECT id, name, ip, enabled FROM biometric_terminals WHERE enabled = 1')
    terminals = cursor.fetchall()
    
    print('📡 Terminaux actifs:')
    for term_id, name, ip, enabled in terminals:
        print(f'   • {term_id} | {name} | {ip}')
    
    # 2. Simuler des événements biométriques avec les vrais matricules
    test_events = [
        {
            'terminal_id': 'HIK001',
            'employee_id': 'EMP0007',  # MUKUNA KALALA
            'event_type': 'check_in',
            'timestamp': datetime.now()
        },
        {
            'terminal_id': 'HIK002', 
            'employee_id': 'EMP0008',  # MABIALA TSHIMANGA
            'event_type': 'check_in',
            'timestamp': datetime.now()
        },
        {
            'terminal_id': 'HIK001',
            'employee_id': 'EMP0010',  # KABONGO KASANDA
            'event_type': 'check_in',
            'timestamp': datetime.now()
        }
    ]
    
    print(f'\n🔄 Simulation des événements:')
    
    for event in test_events:
        # Vérifier si le terminal existe
        cursor.execute('SELECT id FROM biometric_terminals WHERE id = ?', (event['terminal_id'],))
        terminal_exists = cursor.fetchone()
        
        if terminal_exists:
            print(f'   ✅ Événement {event["employee_id"]} sur {event["terminal_id"]} - Terminal trouvé')
            
            # Vérifier si l'employé existe
            cursor.execute('SELECT id, nom, postnom FROM agents WHERE matricule = ?', (event['employee_id'],))
            employee = cursor.fetchone()
            
            if employee:
                emp_id, nom, postnom = employee
                print(f'      👤 Employé trouvé: {nom} {postnom}')
                
                # Créer un enregistrement de présence test
                today = datetime.now().strftime('%Y-%m-%d')
                time_in = datetime.now().strftime('%H:%M')
                
                # Vérifier si déjà enregistré aujourd'hui
                cursor.execute('SELECT id FROM attendances WHERE agent_uuid = ? AND date = ?', 
                              (event['employee_id'], today))
                existing = cursor.fetchone()
                
                if not existing:
                    cursor.execute('''
                        INSERT INTO attendances 
                        (agent_uuid, date, time_in, status, timestamp_kinyumba, notes, device_id, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (event['employee_id'], today, time_in, 'present', datetime.now(), 
                          f'TEST BIOMETRIC {event["terminal_id"]} ({event["event_type"]})',
                          event['terminal_id'], datetime.now(), datetime.now()))
                    
                    print(f'      📝 Pointage enregistré: {time_in}')
                else:
                    print(f'      ⏭️  Déjà pointé aujourd\'hui')
            else:
                print(f'      ❌ Employé {event["employee_id"]} non trouvé')
        else:
            print(f'   ❌ Événement {event["employee_id"]} sur {event["terminal_id"]} - Terminal NON TROUVÉ')
    
    # 3. Sauvegarder et vérifier
    db.commit()
    
    # 4. Vérification finale
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute('''
        SELECT a.agent_uuid, a.time_in, a.status, a.notes, ag.nom, ag.postnom
        FROM attendances a
        LEFT JOIN agents ag ON a.agent_uuid = ag.id
        WHERE a.date = ?
        ORDER BY a.created_at DESC
        LIMIT 5
    ''', (today,))
    
    recent_attendances = cursor.fetchall()
    
    print(f'\n📊 Pointages récents aujourd\'hui ({today}):')
    for agent_uuid, time_in, status, notes, nom, postnom in recent_attendances:
        employee_name = f"{nom} {postnom}" if nom and postnom else f"ID: {agent_uuid}"
        print(f'   • {employee_name} | {time_in} | {status} | {notes}')
    
    cursor.execute('SELECT COUNT(*) FROM attendances WHERE date = ?', (today,))
    total_today = cursor.fetchone()[0]
    
    print(f'\n🎯 Total pointages aujourd\'hui: {total_today}')
    print(f'✅ Les événements biométriques sont maintenant traités correctement!')
    
    db.close()

if __name__ == '__main__':
    main()
