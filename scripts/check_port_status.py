#!/usr/bin/env python3
"""
Script pour vérifier si les ports sont ouverts sur le terminal
"""

import socket
import sys
import time

def check_port(ip, port, timeout=3):
    """Vérifier si un port est ouvert"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        start_time = time.time()
        result = sock.connect_ex((ip, port))
        end_time = time.time()
        
        response_time = round((end_time - start_time) * 1000, 2)
        
        sock.close()
        
        if result == 0:
            return True, response_time, f"Port {port} ouvert"
        else:
            return False, None, f"Port {port} fermé"
            
    except socket.gaierror:
        return False, None, f"IP {ip} invalide"
    except Exception as e:
        return False, None, f"Erreur: {str(e)}"

def main():
    """Fonction principale"""
    print("🔍 Vérification des Ports - Terminal Mugunga")
    print("=" * 50)
    
    terminal_ip = "192.168.1.37"
    ports_to_check = [7660, 80, 8080, 554]  # Ports courants
    
    print(f"🎯 Cible: {terminal_ip}")
    print(f"📋 Ports à vérifier: {', '.join(map(str, ports_to_check))}")
    print()
    
    results = []
    
    for port in ports_to_check:
        print(f"🔍 Test du port {port}...")
        is_open, response_time, message = check_port(terminal_ip, port)
        
        results.append({
            'port': port,
            'open': is_open,
            'response_time': response_time,
            'message': message
        })
        
        status = "✅ OUVERT" if is_open else "❌ FERMÉ"
        print(f"   Port {port}: {status}")
        
        if response_time:
            print(f"   Temps: {response_time}ms")
        
        print(f"   Détails: {message}")
        print()
    
    # Résumé
    print("📊 Résumé des Tests:")
    print("-" * 30)
    
    open_ports = [r for r in results if r['open']]
    
    print(f"Ports ouverts: {len(open_ports)}")
    for result in open_ports:
        print(f"   ✅ Port {result['port']} ({result['response_time']}ms)")
    
    closed_ports = [r for r in results if not r['open']]
    for result in closed_ports:
        print(f"   ❌ Port {result['port']}")
    
    print()
    print("🎯 Recommandations:")
    
    if any(r['port'] == 7660 and r['open'] for r in results):
        print("✅ Port EHOME 7660 ouvert - Le terminal est prêt!")
        print("🌐 La connexion depuis l'interface devrait fonctionner")
    else:
        print("❌ Port EHOME 7660 fermé - Vérifier:")
        print("   1. Que le terminal est allumé")
        print("   2. Que le service EHOME est actif")
        print("   3. La configuration réseau du terminal")
        print("   4. Le firewall bloque le port 7660")
    
    if any(r['port'] == 80 and r['open'] for r in results):
        print("✅ Port 80 (web) ouvert - Interface web accessible")
    
    print()
    print("🔧 Commandes utiles:")
    print(f"   Telnet: telnet {terminal_ip} 7660")
    print(f"   Curl: curl -v telnet://{terminal_ip}:7660")
    print(f"   Port scan: nmap -p 7660 {terminal_ip}")

if __name__ == "__main__":
    main()
