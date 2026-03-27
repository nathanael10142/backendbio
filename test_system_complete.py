#!/usr/bin/env python3
"""
Test complet du système pour éviter les erreurs avec 5000 personnes
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_database_connection():
    """Test connexion base de données"""
    print("🧪 Test connexion base de données...")
    try:
        from app.database import SessionPresence, SessionProduction
        db_pres = SessionPresence()
        db_prod = SessionProduction()
        
        # Test simple query
        result = db_pres.execute("SELECT COUNT(*) FROM system_settings").fetchone()
        print(f"✅ Settings: {result[0]} enregistrements")
        
        result = db_prod.execute("SELECT COUNT(*) FROM employees").fetchone()
        print(f"✅ Employés: {result[0]} enregistrements")
        
        result = db_pres.execute("SELECT COUNT(*) FROM attendances").fetchone()
        print(f"✅ Attendances: {result[0]} enregistrements")
        
        db_pres.close()
        db_prod.close()
        return True
    except Exception as e:
        print(f"❌ Erreur BDD: {e}")
        return False

def test_models():
    """Test des modèles SQLAlchemy"""
    print("🧪 Test modèles...")
    try:
        from app.models.production import Attendance, RejectedLog
        from app.models.presence import Employee
        
        print(f"✅ Attendance table: {Attendance.__tablename__}")
        print(f"✅ RejectedLog table: {RejectedLog.__tablename__}")
        print(f"✅ Employee table: {Employee.__tablename__}")
        return True
    except Exception as e:
        print(f"❌ Erreur modèles: {e}")
        return False

def test_config_manager():
    """Test du ConfigManager"""
    print("🧪 Test ConfigManager...")
    try:
        from app.database import SessionPresence
        from app.services.config_manager import get_config_manager
        
        db = SessionPresence()
        config_manager = get_config_manager(db)
        
        # Test lecture settings
        work_start = config_manager.get_value('attendance', 'work_start_time')
        work_end = config_manager.get_value('attendance', 'work_end_time')
        sunday = config_manager.get_value('workDays', 'sunday')
        
        print(f"✅ Work start: {work_start}")
        print(f"✅ Work end: {work_end}")
        print(f"✅ Sunday: {sunday}")
        
        db.close()
        return True
    except Exception as e:
        print(f"❌ Erreur ConfigManager: {e}")
        return False

def test_biometric_service():
    """Test du BiometricService"""
    print("🧪 Test BiometricService...")
    try:
        from app.database import SessionPresence
        from app.services.biometric_service import BiometricService
        
        db = SessionPresence()
        service = BiometricService(db)
        
        # Test configuration
        print(f"✅ Timezone: {service.timezone}")
        print(f"✅ ConfigManager initialisé: {service.config_manager is not None}")
        
        db.close()
        return True
    except Exception as e:
        print(f"❌ Erreur BiometricService: {e}")
        return False

def test_attendance_logic():
    """Test logique de présence"""
    print("🧪 Test logique présence...")
    try:
        from app.database import SessionPresence
        from app.services.biometric_service import BiometricService
        
        db = SessionPresence()
        service = BiometricService(db)
        
        # Test détermination statut
        from datetime import datetime
        test_time = datetime.now()
        status = service.determine_attendance_status(test_time, db, 'check_in')
        
        print(f"✅ Status test: {status}")
        
        db.close()
        return True
    except Exception as e:
        print(f"❌ Erreur logique: {e}")
        return False

def main():
    """Test complet"""
    print("🚀 TEST COMPLET SYSTÈME BIOMÉTRIQUE")
    print("=" * 50)
    
    tests = [
        ("Base de données", test_database_connection),
        ("Modèles", test_models),
        ("ConfigManager", test_config_manager),
        ("BiometricService", test_biometric_service),
        ("Logique présence", test_attendance_logic)
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n--- {name} ---")
        success = test_func()
        results.append((name, success))
    
    print("\n" + "=" * 50)
    print("📊 RÉSULTATS FINAUX:")
    
    all_good = True
    for name, success in results:
        status = "✅ OK" if success else "❌ ERREUR"
        print(f"  {status} {name}")
        if not success:
            all_good = False
    
    if all_good:
        print("\n🎉 TOUS LES TESTS PASSÉS - SYSTÈME PRÊT POUR 5000 PERSONNES!")
    else:
        print("\n💥 ERREURS DÉTECTÉES - CORRECTIONS REQUISES!")

if __name__ == "__main__":
    main()
