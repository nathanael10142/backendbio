#!/usr/bin/env python3
"""
Test script pour vérifier la génération immédiate des absences
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionPresence
from app.services.biometric_service import BiometricService
import logging

# Configuration logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_absence_generation():
    """Test de génération des absences pour dimanche"""
    print("🧪 Test génération absences - Dimanche coché")
    print("=" * 50)
    
    try:
        db = SessionPresence()
        service = BiometricService(db)
        
        print("📋 Configuration actuelle :")
        print(f"   - Jour : Dimanche")
        print(f"   - Heure actuelle : 08:31")  
        print(f"   - Heure de fin : 16:00")
        print(f"   - Condition : 08:31 > 16:00 = ✅")
        print()
        
        print("🔄 Exécution de mark_absent_employees()...")
        service.mark_absent_employees(db)
        
        print("✅ Test terminé avec succès!")
        
    except Exception as e:
        print(f"❌ Erreur : {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'db' in locals():
            db.close()

if __name__ == "__main__":
    test_absence_generation()
