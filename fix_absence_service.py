#!/usr/bin/env python3
"""
CORRECTION DU SERVICE D'ABSENCES
Adaptation du service pour utiliser les bons champs de la base de données
"""

import sqlite3
from datetime import datetime, date, time

def fix_absence_service():
    """Corrige le service d'absences pour qu'il fonctionne correctement"""
    
    print('🔧 CORRECTION DU SERVICE D\'ABSENCES')
    print('=' * 50)
    
    # 1. Vérifier la structure actuelle
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()
    
    cursor.execute('PRAGMA table_info(attendances)')
    columns = cursor.fetchall()
    required_fields = ['agent_uuid', 'date', 'time_in', 'status', 'timestamp_kinyumba']
    
    print('📋 Champs disponibles dans attendances:')
    for col in columns:
        print(f'   • {col[1]} ({col[2]}) {"OBLIGATOIRE" if col[3] else ""}')
    
    # 2. Créer une version corrigée du service
    corrected_service = '''
# CORRECTION POUR app/services/absence_service_final.py

async def create_automatic_absence(self, db: Session, employee: Employee, target_date: date, current_time: datetime):
    """Crée l\'entrée d\'absence dans la base de données avec les bons champs."""
    start_time_str = config_manager.get_value("attendance", "work_start_time", "08:00")
    try:
        start_time = datetime.strptime(start_time_str, "%H:%M").time()
    except:
        start_time = time(8, 0)  # Fallback
    
    # Création de l\'objet Attendance avec TOUS les champs requis
    absence = Attendance(
        agent_uuid=str(employee.id).strip(),
        date=target_date,
        time_in=start_time,  # Champ OBLIGATOIRE
        status='absent',
        timestamp_kinyumba=current_time,  # Champ OBLIGATOIRE
        notes=f'AUTO-ABSENCE ({current_time.strftime("%H:%M")})',
        device_id='SYSTEM_V3',
        sync_status='synced',
        timezone='Africa/Lubumbashi',
        created_at=current_time,
        updated_at=current_time
    )
    db.add(absence)
    logger.warning(f"⚠️ Absence générée : {employee.name} (ID: {employee.id})")
'''
    
    print('\n📝 CODE CORRIGÉ:')
    print(corrected_service)
    
    # 3. Test avec les vraies données
    today = date.today()
    current_time = datetime.now()
    
    print(f'\n🧪 TEST AVEC DONNÉES RÉELLES:')
    print(f'   • Date: {today}')
    print(f'   • Heure: {current_time.strftime("%H:%M")}')
    
    # Récupérer un employé test
    cursor.execute('SELECT id, matricule, nom, postnom FROM agents LIMIT 1')
    employee = cursor.fetchone()
    
    if employee:
        emp_id, matricule, nom, postnom = employee
        print(f'   • Employé test: {nom} {postnom} (ID: {emp_id})')
        
        # Vérifier si déjà enregistré
        cursor.execute('SELECT id FROM attendances WHERE agent_uuid = ? AND date = ?', 
                      (str(emp_id), today))
        existing = cursor.fetchone()
        
        if not existing:
            # Créer l'enregistrement avec la bonne structure
            work_start_time = '08:00'
            cursor.execute('''
                INSERT INTO attendances 
                (agent_uuid, date, time_in, status, timestamp_kinyumba, notes, device_id, sync_status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (str(emp_id), today, work_start_time, 'absent', current_time, 
                  f'TEST AUTO-ABSENCE ({current_time.strftime("%H:%M")})',
                  'SYSTEM_FIXED', 'synced', current_time, current_time))
            
            db.commit()
            print('✅ Enregistrement test créé avec succès')
        else:
            print('⏭️  Employé déjà enregistré aujourd\'hui')
    
    # 4. Vérification finale
    cursor.execute('SELECT COUNT(*) FROM attendances WHERE date = ?', (today,))
    count = cursor.fetchone()[0]
    print(f'\n📊 Total enregistrements aujourd\'hui: {count}')
    
    db.close()

if __name__ == '__main__':
    fix_absence_service()
