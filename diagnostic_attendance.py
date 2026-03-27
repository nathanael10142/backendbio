#!/usr/bin/env python3
"""
DIAGNOSTIC DU PROBLÈME DE MARQUAGE DE STATUT
Analyse complète du système de pointage UNIGOM Biométrie
"""

import sqlite3
from datetime import datetime

def main():
    db = sqlite3.connect('test_local.db')
    cursor = db.cursor()

    print('🔍 DIAGNOSTIC DU PROBLÈME DE MARQUAGE DE STATUT:')
    print('=' * 60)

    # 1. Vérifier s'il y a des employés
    cursor.execute('SELECT COUNT(*) FROM agents')
    total_employees = cursor.fetchone()[0]
    print(f'📋 Total employés dans la BDD: {total_employees}')

    # 2. Vérifier les paramètres de attendance
    cursor.execute('SELECT category, key_name, value FROM system_settings WHERE category = "attendance"')
    attendance_settings = cursor.fetchall()
    print(f'⚙️ Paramètres attendance: {len(attendance_settings)} trouvés')
    for cat, name, value in attendance_settings:
        print(f'   • {name}: {value}')

    # 3. Vérifier les pointages d'aujourd'hui
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute('SELECT COUNT(*) FROM attendances WHERE date = ?', (today,))
    today_count = cursor.fetchone()[0]
    print(f'📊 Pointages aujourd\'hui ({today}): {today_count}')

    # 4. Heure actuelle
    current_time = datetime.now().strftime('%H:%M')
    print(f'⏰ Heure actuelle: {current_time}')

    # 5. Vérifier si le service d'absences doit s'exécuter
    if attendance_settings:
        work_start = next((val for cat, key, val in attendance_settings if key == 'work_start_time'), '08:00')
        print(f'🕐 Heure de début travail: {work_start}')
        if current_time > work_start:
            print('🚨 L\'heure de début de travail est passée - les absences devraient être marquées')
        else:
            print('⏳ L\'heure de début de travail n\'est pas encore atteinte')

    # 6. Diagnostic final
    print('\n🔧 DIAGNOSTIC FINAL:')
    if total_employees == 0:
        print('❌ Aucun employé dans la base de données')
    elif today_count == 0 and current_time > '08:00':
        print('❌ PROBLÈME CONFIRMÉ: Des employés existent mais aucun pointage aujourd\'hui')
        print('🔧 CAUSES POSSIBLES:')
        print('   • Le service d\'absences n\'est pas démarré')
        print('   • La configuration attendance est incorrecte')
        print('   • La connexion à la base de données est défaillante')
        print('   • Le backend n\'est pas en cours d\'exécution')
    else:
        print('✅ Le système semble fonctionner correctement')

    db.close()

if __name__ == '__main__':
    main()
