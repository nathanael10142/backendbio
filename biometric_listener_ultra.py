#!/usr/bin/env python3
"""
UNIGOM Biométrie - Listener ULTRA-SIMPLIFIÉ
Traitement direct des scans sans mapping - ID direct depuis terminal
HEURE FORCÉE : KINYUMBA (CAT - UTC+2) - Indépendant de la localisation du serveur
"""

import socket
import re
import logging
from datetime import datetime
from typing import Optional
import asyncio
import json
import pytz

# Configuration
IP_LISTEN = "0.0.0.0"
PORT = 7661  # Port différent pour test

# Fuseau horaire de KINYUMBA (CAT - Central Africa Time)
GOMA_TZ = pytz.timezone('Africa/Lubumbashi')  # Africa/Lubumbashi = même timezone que KINYUMBA

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class BiometricListenerUltra:
    """Listener ultra-simplifié pour terminaux biométriques"""
    
    def __init__(self):
        self.host = IP_LISTEN
        self.port = PORT
        self.running = False
        
    def extract_employee_id(self, hex_data: str) -> Optional[str]:
        """
        Extraction directe de l'ID employé depuis la trame ASCII
        Plus besoin de mapping - l'ID est envoyé en clair dans le Card No.
        """
        try:
            # Convertir hex en bytes
            bytes_data = bytes.fromhex(hex_data)
            
            # Décoder en ASCII pour trouver l'ID
            decoded = bytes_data.decode('ascii', errors='ignore')
            logger.info(f"🔍 Données décodées: '{decoded}'")
            
            # Chercher un pattern de 8 chiffres (format 00000005)
            match = re.search(r'\d{8}', decoded)
            if match:
                employee_id = match.group(0)
                logger.info(f"✅ ID employé trouvé: {employee_id}")
                return employee_id
                
            # Si pas 8 chiffres, chercher n'importe quelle séquence numérique
            match = re.search(r'\d+', decoded)
            if match:
                employee_id = match.group(0).zfill(8)  # Formatter sur 8 chiffres
                logger.info(f"✅ ID employé formaté: {employee_id}")
                return employee_id
                
        except Exception as e:
            logger.error(f"❌ Erreur extraction ID: {e}")
            
        return None
    
    def determine_event_type(self, hex_data: str) -> str:
        """Déterminer le type d'événement depuis la trame"""
        try:
            bytes_data = bytes.fromhex(hex_data)
            
            # Patterns typiques dans les trames Hikvision
            if b'face' in bytes_data.lower():
                return "face_recognition"
            elif b'finger' in bytes_data.lower():
                return "fingerprint"
            elif b'card' in bytes_data.lower():
                return "card"
            else:
                return "check_in"  # Par défaut
                
        except:
            return "check_in"
    
    async def process_attendance(self, employee_id: str, event_type: str, raw_data: str):
        """Traiter le pointage de l'employé avec HEURE DE KINYUMBA FORCÉE"""
        try:
            # 🔥 CRITIQUE : Forcer l'heure de KINYUMBA (UTC+2) - Indépendant de la localisation du serveur
            utc_now = datetime.now(pytz.UTC)
            goma_time = utc_now.astimezone(GOMA_TZ)
            timestamp = goma_time.isoformat()
            
            logger.info(f"🌍 HEURE FORCÉE KINYUMBA:")
            logger.info(f"   📍 Serveur UTC: {utc_now.strftime('%Y-%m-%d %H:%M:%S')} UTC")
            logger.info(f"   🎯 KINYUMBA CAT: {goma_time.strftime('%Y-%m-%d %H:%M:%S')} (UTC+2)")
            logger.info(f"   ⏰ Timestamp ISO: {timestamp}")
            
            logger.info(f"🎯 POINTAGE TRAITÉ:")
            logger.info(f"   📋 ID Employé: {employee_id}")
            logger.info(f"   🔄 Type: {event_type}")
            logger.info(f"   📍 Lieu: KINYUMBA (CAT - UTC+2)")
            
            # Ici vous pouvez ajouter:
            # - Enregistrement en base de données
            # - Calcul de paie
            # - Notification webhook
            # - Export vers Excel
            
            # Simulation enregistrement BDD avec heure de KINYUMBA
            attendance_record = {
                "employee_id": employee_id,
                "event_type": event_type,
                "timestamp_kinyumba": timestamp,
                "timezone": "Africa/Lubumbashi",
                "server_utc": utc_now.isoformat(),
                "processed": True
            }
            
            logger.info(f"💾 Enregistrement créé avec heure KINYUMBA: {attendance_record}")
            
            # Retourner succès
            return {
                "status": "success",
                "employee_id": employee_id,
                "timestamp_kinyumba": timestamp,
                "timezone": "Africa/Lubumbashi",
                "message": f"Pointage enregistré pour {employee_id} (heure KINYUMBA)"
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur traitement pointage: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    async def handle_client(self, reader, writer):
        """Gérer les connexions clientes"""
        client_address = writer.get_extra_info('peername')
        logger.info(f"🔌 Client connecté: {client_address}")
        
        try:
            while True:
                # Lire les données du terminal
                data = await reader.read(1024)
                if not data:
                    break
                
                # Convertir en hex pour traitement
                hex_data = data.hex()
                logger.info(f"📡 Données reçues: {len(data)} bytes")
                logger.info(f"🔍 HEX: {hex_data}")
                
                # Extraire l'ID employé directement
                employee_id = self.extract_employee_id(hex_data)
                
                if employee_id:
                    # Déterminer le type d'événement
                    event_type = self.determine_event_type(hex_data)
                    
                    # Traiter le pointage
                    result = await self.process_attendance(employee_id, event_type, hex_data)
                    
                    # Envoyer réponse de succès
                    response = json.dumps({
                        "status": "ack",
                        "employee_id": employee_id,
                        "timestamp_kinyumba": datetime.now(pytz.UTC).astimezone(GOMA_TZ).isoformat(),
                        "timezone": "Africa/Lubumbashi",
                        "result": result
                    })
                else:
                    # ID non trouvé
                    response = json.dumps({
                        "status": "error",
                        "message": "ID employé non trouvé dans la trame",
                        "timestamp_kinyumba": datetime.now(pytz.UTC).astimezone(GOMA_TZ).isoformat(),
                        "timezone": "Africa/Lubumbashi"
                    })
                
                # Envoyer la réponse
                writer.write(response.encode() + b'\n')
                await writer.drain()
                
        except Exception as e:
            logger.error(f"❌ Erreur client {client_address}: {e}")
        finally:
            writer.close()
            await writer.wait_closed()
            logger.info(f"🔌 Client déconnecté: {client_address}")
    
    async def start_server(self):
        """Démarrer le serveur d'écoute"""
        try:
            server = await asyncio.start_server(
                self.handle_client,
                self.host,
                self.port
            )
            
            self.running = True
            logger.info(f"🚀 Serveur démarré sur {self.host}:{self.port}")
            logger.info("🎯 En attente des scans biométriques...")
            
            async with server:
                await server.serve_forever()
                
        except Exception as e:
            logger.error(f"❌ Erreur démarrage serveur: {e}")
            self.running = False
    
    async def stop_server(self):
        """Arrêter le serveur"""
        self.running = False
        logger.info("🛑 Arrêt du serveur...")

# Fonction principale
async def main():
    """Point d'entrée principal"""
    logger.info("=" * 60)
    logger.info("🎯 UNIGOM Biométrie - Listener ULTRA-SIMPLIFIÉ")
    logger.info("=" * 60)
    logger.info(f"📡 Écoute sur {IP_LISTEN}:{PORT}")
    logger.info("🔄 Traitement direct des ID (plus de mapping)")
    logger.info("=" * 60)
    
    listener = BiometricListenerUltra()
    
    try:
        await listener.start_server()
    except KeyboardInterrupt:
        logger.info("\n🛑 Arrêt demandé par l'utilisateur")
        await listener.stop_server()
    except Exception as e:
        logger.error(f"❌ Erreur fatale: {e}")
        await listener.stop_server()

# Point d'entrée pour execution directe
if __name__ == "__main__":
    asyncio.run(main())
