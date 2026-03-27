#!/usr/bin/env python3
"""
Script de test manuel de connexion EHOME
"""

import asyncio
import time
import sys
import os

async def test_ehome_connection(ip, port, timeout=5.0):
    """Test de connexion EHOME manuel"""
    print(f"🔍 Test de connexion EHOME vers {ip}:{port}")
    print(f"⏱️ Timeout: {timeout}s")
    
    start_time = time.time()
    
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(ip, port),
            timeout=timeout
        )
        
        end_time = time.time()
        response_time = round((end_time - start_time) * 1000, 2)
        
        writer.close()
        await writer.wait_closed()
        
        print(f"✅ Connexion réussie!")
        print(f"📊 Temps de réponse: {response_time}ms")
        print(f"🕐 Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        return True, response_time, None
        
    except asyncio.TimeoutError:
        error_msg = f"Timeout après {timeout}s"
        print(f"❌ {error_msg}")
        return False, None, error_msg
        
    except ConnectionRefusedError:
        error_msg = "Connexion refusée"
        print(f"❌ {error_msg}")
        return False, None, error_msg
        
    except OSError as e:
        error_msg = f"Erreur réseau: {str(e)}"
        print(f"❌ {error_msg}")
        return False, None, error_msg

async def main():
    """Fonction principale de test"""
    print("🏠 Test de Connexion EHOME - Terminal Mugunga")
    print("=" * 50)
    
    # Configuration pour mugunga
    terminal_ip = "192.168.1.37"
    ehome_port = 7660
    
    print(f"🎯 Cible: {terminal_ip}:{ehome_port}")
    print()
    
    # Test 1: Connexion directe
    success, response_time, error = await test_ehome_connection(terminal_ip, ehome_port)
    
    print()
    print("📋 Résultat du Test:")
    print(f"   Succès: {'✅ Oui' if success else '❌ Non'}")
    if response_time:
        print(f"   Temps: {response_time}ms")
    if error:
        print(f"   Erreur: {error}")
    
    print()
    print("🔧 Dépannage:")
    if not success:
        print("1. Vérifier que le terminal est allumé")
        print("2. Vérifier l'IP du terminal")
        print("3. Vérifier le port EHOME (7660)")
        print("4. Vérifier le firewall")
        print("5. Tester avec: telnet {} {}".format(terminal_ip, ehome_port))
    else:
        print("✅ La connexion EHOME fonctionne parfaitement!")
        print("🌐 Le terminal est accessible")

if __name__ == "__main__":
    asyncio.run(main())
