#!/usr/bin/env python3
"""
TEST DE MARQUAGE DE STATUT MANUEL
Simulation du processus de marquage des absences
"""

import sqlite3
from datetime import datetime, date

def main():
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()
    
    print('🧪 TEST DE MARQUAGE DE STATUT MANUEL')
    print('=' * 50)
    
    # 1. Récupérer les employés actifs
    cursor.execute('SELECT id, matricule, nom, postnom FROM agents LIMIT 5')
    employees = cursor.fetchall()
    
    if not employees:
        print('❌ Aucun employé trouvé')
        return
    
    print(f'👥 {len(employees)} employés trouvés pour le test')
    
    # 2. Récupérer les paramètres attendance
    cursor.execute('SELECT key_name, value FROM system_settings WHERE category = "attendance"')
    settings = dict(cursor.fetchall())
    
    work_start_time = settings.get('work_start_time', '08:00')
    print(f'⏰ Heure de début travail: {work_start_time}')
    
    # 3. Simuler le marquage pour aujourd'hui
    today = date.today()
    current_time = datetime.now()
    
    print(f'📅 Date du jour: {today}')
    print(f'🕐 Heure actuelle: {current_time.strftime("%H:%M")}')
    
    # 4. Vérifier si des enregistrements existent déjà
    cursor.execute('SELECT COUNT(*) FROM attendances WHERE date = ?', (today,))
    existing_count = cursor.fetchone()[0]
    print(f'📊 Enregistrements existants aujourd\'hui: {existing_count}')
    
    # 5. Créer des enregistrements de test
    for emp_id, matricule, nom, postnom in employees:
        # Vérifier si déjà enregistré aujourd'hui
        cursor.execute('SELECT id FROM attendances WHERE agent_uuid = ? AND date = ?', 
                      (str(emp_id), today))
        existing = cursor.fetchone()
        
        if existing:
            print(f'⏭️  {nom} {postnom} déjà enregistré')
            continue
        
        # Simuler un statut basé sur l'heure actuelle
        if current_time.hour < 8:
            status = 'not_checked_in'
            time_in = work_start_time  # Valeur par défaut
        elif current_time.hour == 8 and current_time.minute <= 30:
            status = 'present'
            time_in = current_time.strftime('%H:%M')
        else:
            status = 'absent'
            time_in = work_start_time  # Pour les absences, mettre l'heure de début travail
        
        # Insérer l'enregistrement
        cursor.execute('''
            INSERT INTO attendances (agent_uuid, date, time_in, status, timestamp_kinyumba, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (str(emp_id), today, time_in, status, current_time, current_time))
        
        print(f'✅ {nom} {postnom} marqué comme {status}')
    
    # 6. Sauvegarder et afficher le résultat
    db.commit()
    
    cursor.execute('SELECT COUNT(*) FROM attendances WHERE date = ?', (today,))
    final_count = cursor.fetchone()[0]
    
    print(f'\n🎯 RÉSULTAT FINAL:')
    print(f'   • Enregistrements aujourd\'hui: {final_count}')
    print(f'   • Nouveaux enregistrements: {final_count - existing_count}')
    
    # 7. Afficher la distribution des statuts
    cursor.execute('''
        SELECT status, COUNT(*) 
        FROM attendances 
        WHERE date = ? 
        GROUP BY status
    ''', (today,))
    
    stats = cursor.fetchall()
    print(f'   • Distribution des statuts:')
    for status, count in stats:
        print(f'     - {status}: {count}')
    
    db.close()

if __name__ == '__main__':
    main()
