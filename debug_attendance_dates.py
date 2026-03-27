#!/usr/bin/env python3
"""
Déboguer les dates des pointages
"""

import sys
import os
from datetime import datetime, date
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionProduction
from app.models.production import Attendance
from sqlalchemy import func

def debug_attendance_dates():
    """Déboguer les dates des pointages"""
    
    print("🔍 Débogage des dates des pointages...")
    
    today = date.today()
    print(f"📅 Date du jour: {today}")
    print(f"📅 Type de today: {type(today)}")
    
    # Base de données production
    db_production = SessionProduction()
    try:
        # Tous les pointages du jour
        attendances = db_production.query(Attendance).filter(
            Attendance.date >= today,
            Attendance.date < today.replace(day=today.day + 1) if today.day < 31 else today.replace(month=today.month + 1, day=1)
        ).all()
        
        print(f"\n📊 TOUS LES POINTAGES DU JOUR ({len(attendances)}):")
        for att in attendances:
            print(f"   Agent: {att.agent_uuid}")
            print(f"   Date: {att.date} (type: {type(att.date)})")
            print(f"   Date.date(): {att.date.date()}")
            print(f"   == today: {att.date.date() == today}")
            print(f"   Status: {att.status}")
            print(f"   ---")
        
        # Test des filtres de l'API
        print(f"\n🔍 TEST DES FILTRES API:")
        
        present_count = db_production.query(func.count(Attendance.id)).filter(
            Attendance.date == today, Attendance.status == 'present'
        ).scalar() or 0
        
        absent_count = db_production.query(func.count(Attendance.id)).filter(
            Attendance.date == today, Attendance.status == 'absent'
        ).scalar() or 0
        
        late_count = db_production.query(func.count(Attendance.id)).filter(
            Attendance.date == today, Attendance.status == 'late'
        ).scalar() or 0
        
        print(f"   Présents (API): {present_count}")
        print(f"   Absents (API): {absent_count}")
        print(f"   Retards (API): {late_count}")
        
        # Test avec filtre corrigé
        print(f"\n🔧 TEST AVEC FILTRE CORRIGÉ:")
        
        present_count_fixed = db_production.query(func.count(Attendance.id)).filter(
            func.date(Attendance.date) == today, Attendance.status == 'present'
        ).scalar() or 0
        
        absent_count_fixed = db_production.query(func.count(Attendance.id)).filter(
            func.date(Attendance.date) == today, Attendance.status == 'absent'
        ).scalar() or 0
        
        late_count_fixed = db_production.query(func.count(Attendance.id)).filter(
            func.date(Attendance.date) == today, Attendance.status == 'late'
        ).scalar() or 0
        
        print(f"   Présents (corrigé): {present_count_fixed}")
        print(f"   Absents (corrigé): {absent_count_fixed}")
        print(f"   Retards (corrigé): {late_count_fixed}")
        
    except Exception as e:
        print(f"❌ Erreur débogage: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db_production.close()
    
    print("\n🎯 Débogage terminé !")

if __name__ == "__main__":
    debug_attendance_dates()
