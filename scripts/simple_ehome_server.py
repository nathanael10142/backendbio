#!/usr/bin/env python3
"""
Serveur EHOME simple pour test local
"""

import socket
import threading
import time

def handle_client(client_socket, address):
    """Gérer un client EHOME"""
    print(f"🔗 Connexion EHOME reçue de: {address}")
    
    try:
        # Envoyer un message de bienvenue EHOME
        welcome_msg = b"EHOME_SERVER_READY\n"
        client_socket.send(welcome_msg)
        print(f"📤 Message de bienvenue envoyé à {address}")
        
        # Boucle de communication
        while True:
            try:
                # Recevoir des données avec gestion d'erreurs d'encodage
                data = client_socket.recv(1024)
                if not data:
                    break
                
                # Essayer de décoder en UTF-8, ignorer les erreurs
                try:
                    message = data.decode('utf-8').strip()
                except UnicodeDecodeError:
                    # Si erreur UTF-8, essayer Latin-1
                    try:
                        message = data.decode('latin-1').strip()
                    except:
                        message = f"[RAW_DATA: {len(data)} bytes]"
                
                print(f"📥 Message reçu de {address}: {message}")
                
                # Simuler une réponse EHOME basique
                if "HELLO" in message:
                    response = b"OK:EHOME_CONNECTED\n"
                elif "PING" in message:
                    response = b"PONG:EHOME_ALIVE\n"
                elif "AUTH" in message:
                    response = b"OK:AUTH_SUCCESS\n"
                else:
                    response = b"OK:COMMAND_RECEIVED\n"
                
                client_socket.send(response)
                print(f"📤 Réponse envoyée à {address}: {response.decode('utf-8').strip()}")
                
            except Exception as e:
                print(f"❌ Erreur traitement message: {e}")
                break
                
    except Exception as e:
        print(f"❌ Erreur client {address}: {e}")
    
    finally:
        client_socket.close()
        print(f"🔌 Connexion fermée par {address}")

def start_server(host='192.168.1.37', port=7660):
    """Démarrer le serveur EHOME simple"""
    print(f"🚀 Démarrage du serveur EHOME sur {host}:{port}")
    
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen(5)
        
        print(f"✅ Serveur EHOME en écoute sur {host}:{port}")
        print("🔧 Prêt pour les tests de connexion...")
        print("📋 Appuyez Ctrl+C pour arrêter")
        print()
        
        while True:
            try:
                client_socket, address = server_socket.accept()
                
                # Démarrer un thread pour chaque client
                client_thread = threading.Thread(
                    target=handle_client,
                    args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()
                
            except KeyboardInterrupt:
                print("\n🛑 Arrêt du serveur demandé")
                break
                
    except Exception as e:
        print(f"❌ Erreur démarrage serveur: {e}")
        return False
    
    finally:
        server_socket.close()
        print("✅ Serveur arrêté proprement")
    
    return True

if __name__ == "__main__":
    print("🏠 Serveur EHOME Simple")
    print("=" * 40)
    print("🎯 Serveur EHOME local pour tests")
    print("🌐 Écoute sur 192.168.1.37:7660")
    print()
    
    start_server()
