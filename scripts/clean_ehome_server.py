#!/usr/bin/env python3
"""
Serveur EHOME propre et simple pour test local
"""

import socket
import threading
import time

def handle_client(client_socket, address):
    """Gérer un client EHOME"""
    print(f"🔗 Client connecté: {address[0]}:{address[1]}")
    
    try:
        # Envoyer un message simple
        welcome_msg = "EHOME_READY\n"
        client_socket.send(welcome_msg.encode('ascii'))
        print(f"📤 Message envoyé: EHOME_READY")
        
        # Recevoir et répondre
        while True:
            try:
                data = client_socket.recv(1024)
                if not data:
                    break
                
                message = data.decode('ascii').strip()
                print(f"📥 Reçu: {message}")
                
                # Réponses simples
                if "HELLO" in message:
                    response = "CONNECTED\n"
                elif "PING" in message:
                    response = "ALIVE\n"
                elif "AUTH" in message:
                    response = "AUTH_OK\n"
                else:
                    response = "OK\n"
                
                client_socket.send(response.encode('ascii'))
                print(f"📤 Envoyé: {response.strip()}")
                
            except Exception as e:
                print(f"❌ Erreur: {e}")
                break
                
    except Exception as e:
        print(f"❌ Erreur client: {e}")
    
    finally:
        client_socket.close()
        print(f"🔌 Client déconnecté: {address[0]}:{address[1]}")

def start_server(host='192.168.1.37', port=7660):
    """Démarrer le serveur EHOME simple"""
    print(f"🚀 Démarrage serveur EHOME sur {host}:{port}")
    
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen(5)
        
        print(f"✅ Serveur en écoute sur {host}:{port}")
        print("🔧 Prêt pour les tests...")
        print("📋 Appuyez Ctrl+C pour arrêter")
        print()
        
        while True:
            try:
                client_socket, address = server_socket.accept()
                
                # Thread pour chaque client
                client_thread = threading.Thread(
                    target=handle_client,
                    args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()
                
            except KeyboardInterrupt:
                print("\n🛑 Arrêt demandé")
                break
                
    except Exception as e:
        print(f"❌ Erreur serveur: {e}")
        return False
    
    finally:
        server_socket.close()
        print("✅ Serveur arrêté")
    
    return True

if __name__ == "__main__":
    print("🏠 Serveur EHOME Propre")
    print("=" * 40)
    print("🎯 Test de connexion EHOME local")
    print("🌐 Serveur: 192.168.1.37:7660")
    print()
    
    start_server()
