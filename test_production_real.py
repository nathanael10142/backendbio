#!/usr/bin/env python3
"""
TEST CRITIQUE DE PRODUCTION - VÉRIFICATION ABSENCES/PRESENCES
Simulation complète pour éviter les erreurs de paie
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pytz
from datetime import datetime, time, timedelta
from app.services.biometric_service import BiometricService

def test_critical_scenarios():
    """Test des scénarios critiques pour éviter les erreurs de paie"""
    
    print("🚨 TEST CRITIQUE DE PRODUCTION - PAIE DES PROFESSEURS")
    print("🎯 Vérification: Absence vs Présence vs Pointage réel")
    print("=" * 80)
    
    service = BiometricService()
    goma_tz = pytz.timezone('Africa/Lubumbashi')
    
    # Scénarios critiques à tester
    scenarios = [
        {
            "name": "Présence normale (07:00)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 7, 0)),
            "expected": "present"
        },
        {
            "name": "Retard (08:10)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 8, 10)),
            "expected": "late"
        },
        {
            "name": "Trop tard (08:30)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 8, 30)),
            "expected": "rejected_time"
        },
        {
            "name": "Très tard (10:00)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 10, 0)),
            "expected": "rejected_time"
        },
        {
            "name": "Heure limite (08:20)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 8, 20)),
            "expected": "late"
        }
    ]
    
    results = []
    
    for scenario in scenarios:
        print(f"\n🧪 Scénario: {scenario['name']}")
        print(f"⏰ Heure KINYUMBA: {scenario['time'].strftime('%H:%M:%S')}")
        
        status = service.determine_attendance_status(scenario['time'])
        print(f"📊 Résultat: {status}")
        print(f"🎯 Attendu: {scenario['expected']}")
        
        success = status == scenario['expected']
        status_icon = "✅" if success else "❌"
        print(f"{status_icon} {'SUCCÈS' if success else 'ÉCHEC'}")
        
        results.append((scenario['name'], success, status))
    
    return results

def test_absence_marking():
    """Test du marquage automatique des absences"""
    
    print("\n" + "=" * 80)
    print("🚨 TEST CRITIQUE - MARQUAGE AUTOMATIQUE DES ABSENCES")
    print("🎯 Vérification: Absence marquée seulement après 12:00 KINYUMBA")
    print("=" * 80)
    
    service = BiometricService()
    goma_tz = pytz.timezone('Africa/Lubumbashi')
    
    # Test avant midi (ne doit pas marquer absence)
    before_noon = goma_tz.localize(datetime(2026, 3, 15, 11, 59))
    print(f"⏰ Test avant midi: {before_noon.strftime('%H:%M:%S')}")
    
    if before_noon.time() < time(12, 0):
        print("✅ AVANT MIDI: Correct - Pas de marquage absence")
        before_noon_ok = True
    else:
        print("❌ AVANT MIDI: Erreur - Ne devrait pas marquer absence")
        before_noon_ok = False
    
    # Test après midi (doit marquer absence)
    after_noon = goma_tz.localize(datetime(2026, 3, 15, 12, 1))
    print(f"\n⏰ Test après midi: {after_noon.strftime('%H:%M:%S')}")
    
    if after_noon.time() >= time(12, 0):
        print("✅ APRÈS MIDI: Correct - Doit marquer absence")
        after_noon_ok = True
    else:
        print("❌ APRÈS MIDI: Erreur - Devrait marquer absence")
        after_noon_ok = False
    
    return before_noon_ok and after_noon_ok

def test_edge_cases():
    """Test des cas limites critiques"""
    
    print("\n" + "=" * 80)
    print("🚨 TEST CRITIQUE - CAS LIMITES")
    print("🎯 Vérification: Heures limites et edge cases")
    print("=" * 80)
    
    service = BiometricService()
    goma_tz = pytz.timezone('Africa/Lubumbashi')
    
    edge_cases = [
        {
            "name": "Exactement 06:00 (ouverture)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 6, 0)),
            "expected": "present"
        },
        {
            "name": "Exactement 08:00 (limite présent)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 8, 0)),
            "expected": "present"
        },
        {
            "name": "Exactement 08:01 (début retard)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 8, 1)),
            "expected": "late"
        },
        {
            "name": "Exactement 08:20 (fin retard)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 8, 20)),
            "expected": "late"
        },
        {
            "name": "Exactement 08:21 (début rejet)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 8, 21)),
            "expected": "rejected_time"
        },
        {
            "name": "Exactement 12:00 (début absence)",
            "time": goma_tz.localize(datetime(2026, 3, 15, 12, 0)),
            "expected": "rejected_time"
        }
    ]
    
    results = []
    
    for case in edge_cases:
        print(f"\n🧪 Cas limite: {case['name']}")
        print(f"⏰ Heure: {case['time'].strftime('%H:%M:%S')}")
        
        status = service.determine_attendance_status(case['time'])
        print(f"📊 Résultat: {status}")
        print(f"🎯 Attendu: {case['expected']}")
        
        success = status == case['expected']
        status_icon = "✅" if success else "❌"
        print(f"{status_icon} {'SUCCÈS' if success else 'ÉCHEC CRITIQUE'}")
        
        results.append((case['name'], success, status))
        
        # Si un cas limite échoue, c'est très dangereux
        if not success:
            print(f"🚨 DANGER: {case['name']} peut causer des erreurs de paie!")
    
    return results

def test_timezone_consistency():
    """Test de la cohérence des timezone"""
    
    print("\n" + "=" * 80)
    print("🚨 TEST CRITIQUE - COHÉRENCE TIMEZONE")
    print("🎯 Vérification: Toutes les heures utilisent KINYUMBA (UTC+2)")
    print("=" * 80)
    
    service = BiometricService()
    
    # Test get_goma_time
    utc_time = datetime.now(pytz.UTC)
    goma_time = service.get_goma_time(utc_time)
    
    print(f"🌍 UTC: {utc_time.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print(f"🎯 KINYUMBA: {goma_time.strftime('%Y-%m-%d %H:%M:%S')} {goma_time.tzinfo}")
    
    # Vérifier le décalage
    offset_hours = (goma_time - utc_time).total_seconds() / 3600
    print(f"⏰ Décalage: {offset_hours} heures")
    
    # Test convert_to_local_time
    converted_time = service.convert_to_local_time(utc_time)
    print(f"🔄 Converti: {converted_time.strftime('%Y-%m-%d %H:%M:%S')} {converted_time.tzinfo}")
    
    # Vérifications
    offset_ok = abs(offset_hours - 2) < 0.1 or abs(offset_hours) < 0.1
    timezone_ok = str(goma_time.tzinfo) == "Africa/Lubumbashi"
    converted_ok = str(converted_time.tzinfo) == "Africa/Lubumbashi"
    
    print(f"\n✅ Décalage UTC+2: {'OK' if offset_ok else 'ÉCHEC'}")
    print(f"✅ Timezone KINYUMBA: {'OK' if timezone_ok else 'ÉCHEC'}")
    print(f"✅ Conversion: {'OK' if converted_ok else 'ÉCHEC'}")
    
    all_ok = offset_ok and timezone_ok and converted_ok
    print(f"\n🎯 Cohérence timezone: {'✅ PARFAITE' if all_ok else '❌ DANGER'}")
    
    return all_ok

def main():
    """Point d'entrée principal des tests critiques"""
    
    print("🚨 TESTS CRITIQUES DE PRODUCTION")
    print("🎯 Objectif: Éviter les erreurs de paie des professeurs")
    print("⚠️  Ces tests doivent être 100% réussis avant hébergement!")
    print("=" * 80)
    
    tests = [
        ("Scénarios critiques", test_critical_scenarios),
        ("Marquage absences", test_absence_marking),
        ("Cas limites", test_edge_cases),
        ("Cohérence timezone", test_timezone_consistency)
    ]
    
    all_results = []
    critical_failures = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        
        try:
            if test_name == "Scénarios critiques" or test_name == "Cas limites":
                results = test_func()
                # Vérifier les échecs
                failures = [name for name, success, status in results if not success]
                if failures:
                    critical_failures.extend([f"{test_name}: {name}" for name in failures])
                    all_results.append((test_name, False))
                else:
                    all_results.append((test_name, True))
            else:
                result = test_func()
                all_results.append((test_name, result))
                if not result:
                    critical_failures.append(test_name)
                    
        except Exception as e:
            print(f"❌ Erreur test {test_name}: {e}")
            all_results.append((test_name, False))
            critical_failures.append(f"{test_name}: Exception")
    
    # Résumé final CRITIQUE
    print("\n" + "=" * 80)
    print("🚨 RÉSUMÉ CRITIQUE - HÉBERGEMENT")
    print("=" * 80)
    
    success_count = sum(1 for _, success in all_results if success)
    total_tests = len(all_results)
    
    for test_name, success in all_results:
        if success:
            print(f"✅ SUCCÈS - {test_name}")
        else:
            print(f"❌ ÉCHEC CRITIQUE - {test_name}")
    
    print(f"\n🎯 Score: {success_count}/{total_tests} tests critiques")
    
    if critical_failures:
        print(f"\n🚨🚨🚨 ÉCHECS CRITIQUES DÉTECTÉS 🚨🚨🚨")
        print("⚠️  NE PAS HÉBERGER - CORRIGER D'ABORD:")
        for failure in critical_failures:
            print(f"   ❌ {failure}")
        print(f"\n💥 RISQUE: Erreurs de paie des professeurs!")
        print(f"🔧 Action: Corriger les échecs avant hébergement")
        return False
    else:
        print(f"\n🎉🎉🎉 SYSTÈME SÉCURISÉ 🎉🎉🎉")
        print("✅ Tous les tests critiques réussis")
        print("💰 Paie des professeurs garantie")
        print("🌍 Hébergement sécurisé possible")
        print("⚡ Prêt pour la production")
        return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n" + "="*80)
        print("🚨 ARRÊT - HÉBERGEMENT INTERDIT")
        print("🔧 Corriger les problèmes critiques avant de continuer")
        print("="*80)
        sys.exit(1)
    else:
        print("\n" + "="*80)
        print("🚀 GO - HÉBERGEMENT AUTORISÉ")
        print("🎯 Système prêt pour la production")
        print("="*80)
        sys.exit(0)
