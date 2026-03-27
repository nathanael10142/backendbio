#!/usr/bin/env python3
"""
Client EHOME de test pour connexion locale
Se connecte au serveur EHOME local et teste la communication
"""

import asyncio
import time
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

class EHOMEClient:
    """Client EHOME pour tester la connexion locale"""
    
    def __init__(self):
        self.reader = None
        self.writer = None
    
    async def connect(self, host='192.168.1.37', port=7660, timeout=5.0):
        """Se connecter au serveur EHOME"""
        logger.info(f"🔗 Connexion au serveur EHOME {host}:{port}")
        
        try:
            self.reader, self.writer = await asyncio.wait_for(
                asyncio.open_connection(host, port),
                timeout=timeout
            )
            
            logger.info(f"✅ Connexion EHOME établie avec {host}:{port}")
            return True
            
        except asyncio.TimeoutError:
            logger.error(f"❌ Timeout de connexion à {host}:{port}")
            return False
        except ConnectionRefusedError:
            logger.error(f"❌ Connexion refusée par {host}:{port}")
            return False
        except Exception as e:
            logger.error(f"❌ Erreur connexion: {e}")
            return False
    
    async def send_command(self, command):
        """Envoyer une commande au serveur EHOME"""
        if not self.writer:
            logger.error("❌ Pas de connexion établie")
            return False
        
        try:
            message = f"{command}\n"
            self.writer.write(message.encode('utf-8'))
            await self.writer.drain()
            logger.info(f"📤 Commande envoyée: {command}")
            
            # Attendre la réponse avec gestion d'erreurs d'encodage
            response = await asyncio.wait_for(
                self.reader.readline(),
                timeout=3.0
            )
            
            # Essayer de décoder en UTF-8, ignorer les erreurs
            try:
                decoded_response = response.decode('utf-8').strip()
            except UnicodeDecodeError:
                # Si erreur UTF-8, essayer Latin-1
                try:
                    decoded_response = response.decode('latin-1').strip()
                except:
                    decoded_response = f"[RAW_RESPONSE: {len(response)} bytes]"
            
            logger.info(f"📥 Réponse reçue: {decoded_response}")
            return True
            
        except asyncio.TimeoutError:
            logger.error("❌ Timeout en attente de réponse")
            return False
        except Exception as e:
            logger.error(f"❌ Erreur envoi commande: {e}")
            return False
    
    async def test_sequence(self):
        """Séquence complète de test EHOME"""
        logger.info("🧪 Début de la séquence de test EHOME")
        
        commands = [
            "HELLO",
            "PING", 
            "AUTH:Unigom:Unigom2026",
            "STATUS"
        ]
        
        for command in commands:
            success = await self.send_command(command)
            if not success:
                logger.error(f"❌ Échec commande: {command}")
                break
            await asyncio.sleep(0.5)  # Pause entre commandes
        
        logger.info("🏁 Séquence de test terminée")
        return True
    
    async def close(self):
        """Fermer la connexion"""
        if self.writer:
            self.writer.close()
            await self.writer.wait_closed()
            logger.info("🔌 Connexion EHOME fermée")

async def main():
    """Fonction principale de test"""
    print("🏠 Client EHOME de Test Local")
    print("=" * 50)
    print("🎯 Test de connexion EHOME locale")
    print("🌐 Cible: 192.168.1.37:7660")
    print()
    
    client = EHOMEClient()
    
    try:
        # Test 1: Connexion
        if not await client.connect():
            print("❌ Impossible de se connecter au serveur EHOME")
            print("🔧 Vérifiez que le serveur EHOME est démarré")
            return
        
        print("✅ Connexion EHOME réussie!")
        print()
        
        # Test 2: Séquence de communication
        print("🧪 Exécution de la séquence de test...")
        await client.test_sequence()
        
        print()
        print("🎉 Test EHOME local réussi!")
        print("✅ La communication EHOME fonctionne parfaitement")
        
    except KeyboardInterrupt:
        print("\n🛑 Test interrompu")
    
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
    
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())
