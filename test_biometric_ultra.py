#!/usr/bin/env python3
"""
Test script pour le listener biométrique ultra-simplifié
Simule des données de terminaux pour vérifier l'extraction d'ID
"""

import asyncio
import socket
import time

# Données de test simulées (basées sur vos exemples réels)
TEST_DATA = [
    {
        "name": "Employé 00000001",
        "hex": "1044010100094c32323835393531360c44532d4b3154383034424546037606556e69676f6d",
        "expected_id": "00000001"
    },
    {
        "name": "Employé 00000005", 
        "hex": "1044010100094c32323835393531360c44532d4b3154383034424546037606556e69676f6d",
        "expected_id": "00000005"
    },
    {
        "name": "Test ASCII direct",
        "hex": "3030303030303031",  # "00000001" en ASCII hex
        "expected_id": "00000001"
    }
]

async def send_test_data():
    """Envoyer des données de test au listener"""
    
    for test in TEST_DATA:
        print(f"\n🧪 Test: {test['name']}")
        print(f"📡 HEX: {test['hex']}")
        print(f"🎯 ID attendu: {test['expected_id']}")
        
        try:
            # Se connecter au listener
            reader, writer = await asyncio.open_connection('127.0.0.1', 7660)
            
            # Envoyer les données
            raw_data = bytes.fromhex(test['hex'])
            writer.write(raw_data)
            await writer.drain()
            
            # Lire la réponse
            response = await reader.read(1024)
            print(f"📥 Réponse: {response.decode()}")
            
            writer.close()
            await writer.wait_closed()
            
            # Attendre entre les tests
            await asyncio.sleep(1)
            
        except ConnectionRefusedError:
            print("❌ Connection refusée - démarrez d'abord le listener")
            break
        except Exception as e:
            print(f"❌ Erreur: {e}")

def test_extraction_logic():
    """Tester la logique d'extraction directement"""
    
    from biometric_listener_ultra import BiometricListenerUltra
    
    listener = BiometricListenerUltra()
    
    print("\n" + "="*60)
    print("🧪 TEST DIRECT DE L'EXTRACTION")
    print("="*60)
    
    for test in TEST_DATA:
        print(f"\n🔍 Test: {test['name']}")
        print(f"📡 HEX: {test['hex']}")
        
        # Tester l'extraction
        employee_id = listener.extract_employee_id(test['hex'])
        
        print(f"✅ ID trouvé: {employee_id}")
        print(f"🎯 ID attendu: {test['expected_id']}")
        
        if employee_id == test['expected_id']:
            print("✅ SUCCÈS")
        else:
            print("❌ ÉCHEC")

async def main():
    """Point d'entrée principal des tests"""
    print("🚀 TESTS DU LISTENER BIOMÉTRIQUE ULTRA")
    print("="*60)
    
    # Test 1: Logique d'extraction directe
    test_extraction_logic()
    
    # Test 2: Communication réseau (si listener démarré)
    print("\n" + "="*60)
    print("🌐 TEST DE COMMUNICATION RÉSEAU")
    print("⚠️ Démarrez d'abord: python biometric_listener_ultra.py")
    print("="*60)
    
    await send_test_data()
    
    print("\n🎉 TESTS TERMINÉS")

if __name__ == "__main__":
    asyncio.run(main())
