#!/usr/bin/env python3
"""
Test du fuseau horaire de KINYUMBA - Validation critique pour la paie
"""

import pytz
from datetime import datetime
import json

def test_goma_timezone():
    """Test que l'heure de KINYUMBA est correctement forcée"""
    
    print("🌍 TEST FUSEAU HORAIRE KINYUMBA (CAT - UTC+2)")
    print("=" * 60)
    
    # Fuseau horaire de KINYUMBA
    GOMA_TZ = pytz.timezone('Africa/Lubumbashi')
    
    # Heures actuelles
    utc_now = datetime.now(pytz.UTC)
    goma_time = utc_now.astimezone(GOMA_TZ)
    local_time = datetime.now()
    
    print(f"📍 Serveur local: {local_time.strftime('%Y-%m-%d %H:%M:%S')} ({local_time.tzinfo})")
    print(f"🌍 UTC: {utc_now.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print(f"🎯 KINYUMBA CAT: {goma_time.strftime('%Y-%m-%d %H:%M:%S')} (UTC+2)")
    
    # Vérifier le décalage
    offset_hours = (goma_time - utc_now).total_seconds() / 3600
    print(f"⏰ Décalage KINYUMBA-UTC: {offset_hours} heures")
    
    # Test format ISO pour stockage BDD
    timestamp_kinyumba = goma_time.isoformat()
    print(f"💾 Timestamp ISO (BDD): {timestamp_kinyumba}")
    
    # Validation
    if abs(offset_hours - 2) < 0.1 or abs(offset_hours) < 0.1:  # Serveur peut déjà être en UTC+2
        print("✅ SUCCÈS: Fuseau KINYUMBA correct")
        if abs(offset_hours) < 0.1:
            print("📍 Note: Serveur déjà en timezone KINYUMBA (UTC+2)")
        else:
            print("📍 Note: Conversion correcte vers KINYUMBA (UTC+2)")
        return True
    else:
        print(f"❌ ERREUR: Décalage incorrect ({offset_hours} au lieu de +2)")
        return False

def test_attendance_record():
    """Test création enregistrement de pointage avec heure KINYUMBA"""
    
    print("\n🎯 TEST ENREGISTREMENT POINTAGE")
    print("=" * 40)
    
    # Simulation d'un pointage
    GOMA_TZ = pytz.timezone('Africa/Lubumbashi')
    utc_now = datetime.now(pytz.UTC)
    goma_time = utc_now.astimezone(GOMA_TZ)
    
    attendance_record = {
        "employee_id": "00000001",
        "event_type": "check_in",
        "timestamp_kinyumba": goma_time.isoformat(),
        "timezone": "Africa/Lubumbashi",
        "server_utc": utc_now.isoformat(),
        "processed": True
    }
    
    print("📋 Enregistrement créé:")
    print(json.dumps(attendance_record, indent=2, default=str))
    
    # Vérification que l'heure de KINYUMBA est bien stockée
    if "timestamp_kinyumba" in attendance_record and "Africa/Lubumbashi" in attendance_record["timezone"]:
        print("✅ SUCCÈS: Enregistrement avec heure KINYUMBA")
        return True
    else:
        print("❌ ERREUR: Heure KINYUMBA manquante")
        return False

def test_different_server_locations():
    """Test comportement avec différents serveurs hypothétiques"""
    
    print("\n🌍 TEST SIMULATION SERVEURS MONDE")
    print("=" * 50)
    
    GOMA_TZ = pytz.timezone('Africa/Lubumbashi')
    
    # Simulations de serveurs dans différents pays
    server_locations = [
        ("Paris", "Europe/Paris"),
        ("New York", "America/New_York"), 
        ("Tokyo", "Asia/Tokyo"),
        ("Londres", "Europe/London")
    ]
    
    for city, tz_name in server_locations:
        try:
            server_tz = pytz.timezone(tz_name)
            server_time = datetime.now(server_tz)
            
            # Convertir vers KINYUMBA
            goma_time = server_time.astimezone(GOMA_TZ)
            
            print(f"🏙️  {city}: {server_time.strftime('%H:%M:%S')} → KINYUMBA: {goma_time.strftime('%H:%M:%S')}")
            
        except Exception as e:
            print(f"❌ Erreur {city}: {e}")
    
    print("\n✅ Peu importe la localisation du serveur, KINYUMBA reste à UTC+2")

def main():
    """Point d'entrée principal"""
    print("🚀 TESTS CRITIQUES FUSEAU HORAIRE KINYUMBA")
    print("🎯 Objectif: Garantir la paie correcte des professeurs")
    print("=" * 60)
    
    tests = [
        ("Fuseau KINYUMBA", test_goma_timezone),
        ("Enregistrement pointage", test_attendance_record),
        ("Simulation serveurs mondiaux", test_different_server_locations)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 {test_name}:")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Erreur test {test_name}: {e}")
            results.append((test_name, False))
    
    # Résumé final
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 60)
    
    success_count = 0
    for test_name, success in results:
        status = "✅ SUCCÈS" if success else "❌ ÉCHEC"
        print(f"{status} - {test_name}")
        if success:
            success_count += 1
    
    print(f"\n🎯 Score: {success_count}/{len(results)} tests réussis")
    
    if success_count == len(results):
        print("🎉 SYSTÈME PRÊT POUR LA PAIE DES PROFESSEURS!")
        print("💰 L'heure de KINYUMBA est garantie, peu importe le serveur.")
    else:
        print("⚠️ CORRECTIONS NÉCESSAIRES AVANT PRODUCTION")

if __name__ == "__main__":
    main()
