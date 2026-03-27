#!/usr/bin/env python3
"""
Script d'initialisation des paramètres système UNIGOM
À exécuter une seule fois lors du déploiement sur VPS
"""

import sqlite3
import sys
from datetime import datetime

def init_system_settings():
    """Crée les paramètres système par défaut"""
    
    # Paramètres par défaut avec les 3 champs critiques
    default_settings = [
        # System
        ('system', 'default_campus', 'KINYUMBA', 'string', 'Campus par défaut'),
        ('system', 'timezone', 'Africa/Lubumbashi', 'string', 'Fuseau horaire'),
        ('system', 'debug_mode', 'false', 'boolean', 'Mode debug'),
        
        # Attendance - CRITIQUES pour absence_service_final
        ('attendance', 'work_start_time', '07:00', 'string', 'Début travail'),
        ('attendance', 'work_end_time', '16:00', 'string', 'Fin travail'),
        ('attendance', 'entry_deadline', '08:00', 'string', 'Limite entrée'),
        ('attendance', 'grace_period', '5', 'number', 'Délai de grâce (minutes)'),
        ('attendance', 'auto_mark_absent', 'true', 'boolean', 'Marquage auto absences'),
        
        # Les 3 champs qui causaient le flood de logs
        ('attendance', 'entry_start_time', '07:00', 'string', 'Début période pointage entrée'),
        ('attendance', 'exit_start_time', '15:00', 'string', 'Début période pointage sortie'),
        ('attendance', 'exit_end_time', '18:00', 'string', 'Fin période pointage sortie'),
        
        # Autres paramètres attendance
        ('attendance', 'absence_threshold', '60', 'number', 'Seuil absence (minutes)'),
        ('attendance', 'late_threshold', '15', 'number', 'Seuil retard (minutes)'),
        ('attendance', 'grace_limit', '20min', 'string', 'Limite de grâce'),
        
        # Work days
        ('workDays', 'monday', 'true', 'boolean', 'Lundi travaillé'),
        ('workDays', 'tuesday', 'true', 'boolean', 'Mardi travaillé'),
        ('workDays', 'wednesday', 'true', 'boolean', 'Mercredi travaillé'),
        ('workDays', 'thursday', 'true', 'boolean', 'Jeudi travaillé'),
        ('workDays', 'friday', 'true', 'boolean', 'Vendredi travaillé'),
        ('workDays', 'saturday', 'false', 'boolean', 'Samedi travaillé'),
        ('workDays', 'sunday', 'false', 'boolean', 'Dimanche travaillé'),
    ]
    
    try:
        conn = sqlite3.connect('test_local.db')
        cursor = conn.cursor()
        
        created_count = 0
        for category, key, value, dtype, desc in default_settings:
            # Vérifier si le paramètre existe déjà
            cursor.execute('SELECT id FROM system_settings WHERE category=? AND key_name=?', 
                          (category, key))
            if not cursor.fetchone():
                # Insérer seulement si n'existe pas
                cursor.execute('''
                    INSERT INTO system_settings 
                    (category, key_name, value, data_type, description, created_at, updated_at) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (category, key, value, dtype, desc, datetime.now(), datetime.now()))
                created_count += 1
                print(f"✅ Créé: {category}.{key} = {value}")
            else:
                print(f"⏭️  Existe déjà: {category}.{key}")
        
        conn.commit()
        conn.close()
        
        print(f"\n🎉 Initialisation terminée ! {created_count} paramètres créés")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Initialisation des paramètres système UNIGOM...")
    success = init_system_settings()
    sys.exit(0 if success else 1)
