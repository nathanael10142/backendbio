#!/usr/bin/env python3
"""
Serveur EHOME de simulation pour tester localement
Écoute sur le port 7660 et simule les réponses EHOME
"""

import asyncio
import socket
import time
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

class EHOMEProtocol:
    """Protocol EHOME simplifié pour les tests"""
    
    def __init__(self):
        self.buffer = b""
    
    def connection_made(self, transport):
        """Nouvelle connexion établie"""
        peer = transport.get_extra_info('peername')
        logger.info(f"🔗 Connexion EHOME reçue de: {peer}")
        
        # Envoyer un message de bienvenue EHOME
        welcome_msg = b"EHOME_SERVER_READY\n"
        transport.write(welcome_msg)
        logger.info(f"📤 Message de bienvenue envoyé à {peer}")
    
    def data_received(self, data):
        """Données reçues du client"""
        peer = transport.get_extra_info('peername')
        try:
            message = data.decode('utf-8').strip()
            logger.info(f"📥 Message reçu de {peer}: {message}")
            
            # Simuler une réponse EHOME basique
            if "HELLO" in message:
                response = b"OK:EHOME_CONNECTED\n"
            elif "PING" in message:
                response = b"PONG:EHOME_ALIVE\n"
            elif "AUTH" in message:
                response = b"OK:AUTH_SUCCESS\n"
            else:
                response = b"OK:COMMAND_RECEIVED\n"
            
            transport.write(response)
            logger.info(f"📤 Réponse envoyée à {peer}: {response.decode('utf-8').strip()}")
            
        except Exception as e:
            logger.error(f"❌ Erreur traitement message: {e}")
    
    def connection_lost(self, exc):
        """Connexion perdue"""
        peer = transport.get_extra_info('peername')
        if exc:
            logger.error(f"❌ Connexion perdue avec {peer}: {exc}")
        else:
            logger.info(f"🔌 Connexion fermée par {peer}")

async def start_ehome_server(host='192.168.1.37', port=7660):
    """Démarrer le serveur EHOME de simulation"""
    logger.info(f"🚀 Démarrage du serveur EHOME sur {host}:{port}")
    
    loop = asyncio.get_event_loop()
    
    try:
        def protocol_factory():
            return EHOMEProtocol()
        
        server = await loop.create_server(
            protocol_factory,
            (host, port)
        )
        
        logger.info(f"✅ Serveur EHOME en écoute sur {host}:{port}")
        logger.info("🔧 Prêt pour les tests de connexion...")
        logger.info("📋 Appuyez Ctrl+C pour arrêter")
        
        # Servir indéfiniment
        async with server:
            await server.serve_forever()
            
    except Exception as e:
        logger.error(f"❌ Erreur démarrage serveur: {e}")
        return False
    
    return True

def main():
    """Fonction principale"""
    print("🏠 Serveur EHOME de Simulation")
    print("=" * 50)
    print("🎯 Ce serveur simule un terminal EHOME local")
    print("🌐 Il écoute sur 192.168.1.37:7660")
    print("🔧 Utilisé pour tester la connexion EHOME en local")
    print()
    
    try:
        # Démarrer le serveur
        success = asyncio.run(start_ehome_server())
        
        if success:
            print("✅ Serveur EHOME démarré avec succès!")
        else:
            print("❌ Erreur lors du démarrage du serveur")
            
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur EHOME demandé")
        print("✅ Serveur arrêté proprement")
    
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")

if __name__ == "__main__":
    main()
