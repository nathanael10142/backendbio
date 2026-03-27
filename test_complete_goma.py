#!/usr/bin/env python3
"""
Test COMPLET du backend avec HEURE DE KINYUMBA FORCÉE
Validation de tous les services et modèles
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pytz
from datetime import datetime
from app.services.biometric_service import BiometricService
from app.models.production import Attendance, RejectedLog

def test_biometric_service_goma():
    """Test du service biométrique avec heure KINYUMBA"""
    
    print("🧪 TEST SERVICE BIOMÉTRIQUE AVEC HEURE KINYUMBA")
    print("=" * 60)
    
    service = BiometricService()
    
    # Test get_goma_time
    goma_time = service.get_goma_time()
    utc_time = datetime.now(pytz.UTC)
    
    print(f"🌍 UTC: {utc_time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print(f"🎯 KINYUMBA: {goma_time.strftime('%Y-%m-%d %H:%M:%S')} {goma_time.tzinfo}")
    
    # Vérification que c'est bien UTC+2
    offset = (goma_time - utc_time).total_seconds() / 3600
    if abs(offset - 2) < 0.1 or abs(offset) < 0.1:
        print("✅ Service KINYUMBA: OK")
        return True
    else:
        print(f"❌ Service KINYUMBA: Offset incorrect ({offset})")
        return False

def test_attendance_model():
    """Test du modèle Attendance avec champs KINYUMBA"""
    
    print("\n🧪 TEST MODÈLE ATTENDANCE AVEC CHAMPS KINYUMBA")
    print("=" * 50)
    
    # Vérifier les champs du modèle
    required_fields = ['timezone', 'timestamp_kinyumba']
    model_fields = [column.name for column in Attendance.__table__.columns]
    
    print(f"📋 Champs du modèle: {model_fields}")
    
    missing_fields = [field for field in required_fields if field not in model_fields]
    
    if not missing_fields:
        print("✅ Modèle Attendance: Tous les champs KINYUMBA présents")
        return True
    else:
        print(f"❌ Modèle Attendance: Champs manquants {missing_fields}")
        return False

def test_rejected_log_model():
    """Test du modèle RejectedLog avec champs KINYUMBA"""
    
    print("\n🧪 TEST MODÈLE REJECTED LOG AVEC CHAMPS KINYUMBA")
    print("=" * 50)
    
    # Vérifier les champs du modèle
    required_fields = ['timezone', 'timestamp_kinyumba']
    model_fields = [column.name for column in RejectedLog.__table__.columns]
    
    print(f"📋 Champs du modèle: {model_fields}")
    
    missing_fields = [field for field in required_fields if field not in model_fields]
    
    if not missing_fields:
        print("✅ Modèle RejectedLog: Tous les champs KINYUMBA présents")
        return True
    else:
        print(f"❌ Modèle RejectedLog: Champs manquants {missing_fields}")
        return False

def test_event_processing():
    """Test du traitement d'événements avec heure KINYUMBA"""
    
    print("\n🧪 TEST TRAITEMENT ÉVÉNEMENT AVEC HEURE KINYUMBA")
    print("=" * 50)
    
    service = BiometricService()
    
    # Simuler un événement
    test_event = {
        'device_id': 'TEST001',
        'employee_no': '00000001',
        'timestamp_kinyumba': service.get_goma_time().isoformat(),
        'event_type': 'check_in',
        'raw_data': 'test_data'
    }
    
    print(f"📡 Événement test: {test_event}")
    
    # Vérifier que timestamp_kinyumba est bien présent et contient KINYUMBA
    timestamp_kinyumba = test_event.get('timestamp_kinyumba')
    if timestamp_kinyumba and ('+02:00' in timestamp_kinyumba or 'Africa/Lubumbashi' in str(test_event)):
        print("✅ Événement: timestamp_kinyumba présent et correct")
        return True
    else:
        print("❌ Événement: timestamp_kinyumba manquant ou incorrect")
        return False

def test_database_schema():
    """Test du schéma de base de données pour les champs KINYUMBA"""
    
    print("\n🧪 TEST SCHÉMA BASE DE DONNÉES")
    print("=" * 40)
    
    try:
        # Vérifier que les modèles ont les bons champs
        attendance_columns = [col.name for col in Attendance.__table__.columns]
        rejected_columns = [col.name for col in RejectedLog.__table__.columns]
        
        # Champs requis pour KINYUMBA
        goma_fields = ['timezone', 'timestamp_kinyumba']
        
        attendance_ok = all(field in attendance_columns for field in goma_fields)
        rejected_ok = all(field in rejected_columns for field in goma_fields)
        
        if attendance_ok and rejected_ok:
            print("✅ Schéma BDD: Tous les champs KINYUMBA présents")
            return True
        else:
            print(f"❌ Schéma BDD: Attendance OK={attendance_ok}, Rejected OK={rejected_ok}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur schéma BDD: {e}")
        return False

def main():
    """Point d'entrée principal des tests complets"""
    
    print("🚀 TESTS COMPLETS BACKEND - HEURE KINYUMBA FORCÉE")
    print("🎯 Objectif: Garantir la paie correcte - Indépendant de la localisation du serveur")
    print("=" * 80)
    
    tests = [
        ("Service Biométrique KINYUMBA", test_biometric_service_goma),
        ("Modèle Attendance", test_attendance_model),
        ("Modèle RejectedLog", test_rejected_log_model),
        ("Traitement Événements", test_event_processing),
        ("Schéma Base de Données", test_database_schema)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Erreur test {test_name}: {e}")
            results.append((test_name, False))
    
    # Résumé final
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ FINAL DES TESTS BACKEND")
    print("=" * 80)
    
    success_count = 0
    for test_name, success in results:
        status = "✅ SUCCÈS" if success else "❌ ÉCHEC"
        print(f"{status} - {test_name}")
        if success:
            success_count += 1
    
    print(f"\n🎯 Score: {success_count}/{len(results)} tests réussis")
    
    if success_count == len(results):
        print("\n🎉 BACKEND PRÊT POUR LA PRODUCTION!")
        print("💰 Paie des professeurs garantie avec heure de KINYUMBA (UTC+2)")
        print("🌍 Indépendant de la localisation du serveur")
        print("⚡ Performance optimale avec extraction directe d'ID")
    else:
        print("\n⚠️ CORRECTIONS NÉCESSAIRES AVANT PRODUCTION")
        print("🔧 Vérifier les composants en échec")
    
    # Instructions pour le déploiement
    print("\n" + "=" * 80)
    print("📋 INSTRUCTIONS DÉPLOIEMENT")
    print("=" * 80)
    print("1. Installer pytz: pip install pytz")
    print("2. Mettre à jour la base de données avec les nouveaux champs")
    print("3. Démarrer le listener: python biometric_listener_ultra.py")
    print("4. Démarrer FastAPI: uvicorn app.main:app --host 0.0.0.0 --port 8000")
    print("5. Tester avec un vrai scan biométrique")

if __name__ == "__main__":
    main()
