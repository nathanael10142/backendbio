#!/usr/bin/env python3
"""
Intégration Hikvision avec Système Existant
============================================

Intégration complète du SDK Hikvision avec l'architecture Database-First
existante de UNIGOM Biométrie
"""

import os
import sys
from datetime import datetime
from typing import Optional, Dict, Any
import logging

# Ajouter le répertoire parent au path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class HikvisionExistingIntegration:
    """
    Intégration du SDK Hikvision avec le système existant
    Bridge entre le SDK Hikvision et BiometricService
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.Integration")
        self.biometric_service = None
        self.db_session = None
        
    def initialize_biometric_service(self):
        """Initialiser le BiometricService existant"""
        try:
            # Importer le BiometricService existant
            from app.services.biometric_service import BiometricService
            from app.database import get_db
            
            # Créer une session de base de données
            self.db_session = next(get_db())
            
            # Initialiser le BiometricService avec la session DB
            self.biometric_service = BiometricService(self.db_session)
            
            self.logger.info("✅ BiometricService initialisé avec succès")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur initialisation BiometricService: {e}")
            return False
    
    def process_hikvision_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Traiter un événement Hikvision avec le BiometricService existant
        """
        try:
            if not self.biometric_service:
                return {"status": "error", "message": "BiometricService non initialisé"}
            
            # Mapper les données Hikvision vers le format BiometricService
            mapped_data = self._map_hikvision_to_biometric(event_data)
            
            # Traiter avec le BiometricService existant
            result = self.biometric_service.process_attendance_event(mapped_data, self.db_session)
            
            self.logger.info(f"🔄 Événement Hikvision traité: {result.get('status', 'unknown')}")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Erreur traitement événement Hikvision: {e}")
            return {"status": "error", "message": str(e)}
    
    def _map_hikvision_to_biometric(self, hikvision_event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Mapper les données Hikvision vers le format attendu par BiometricService
        """
        try:
            # Format Hikvision → Format BiometricService
            mapped = {
                "device_id": hikvision_event.get("device_id"),
                "employee_no": hikvision_event.get("card_number"),  # card_number → employee_no
                "timestamp": hikvision_event.get("timestamp").isoformat() if hikvision_event.get("timestamp") else None,
                "event_type": hikvision_event.get("event_type", "check_in"),
                "terminal_info": hikvision_event.get("terminal_info", {}),
                "raw_data": hikvision_event.get("raw_xml", "")
            }
            
            self.logger.debug(f"🔄 Mapping Hikvision → BiometricService: {mapped}")
            return mapped
            
        except Exception as e:
            self.logger.error(f"❌ Erreur mapping données: {e}")
            return {}
    
    def validate_terminal_with_config_manager(self, device_id: str) -> Optional[Dict[str, Any]]:
        """
        Valider un terminal avec le ConfigManager existant
        """
        try:
            from app.services.config_manager import get_config_manager
            
            # Utiliser le ConfigManager existant
            config_manager = get_config_manager(self.db_session)
            
            # Récupérer la configuration des terminaux
            terminals_config = config_manager.get_category('biometric_terminals', {})
            
            # Chercher le terminal
            terminal_info = terminals_config.get(device_id)
            if terminal_info and terminal_info.get('enabled', False):
                self.logger.info(f"✅ Terminal validé via ConfigManager: {device_id}")
                return terminal_info
            else:
                self.logger.warning(f"⚠️ Terminal non trouvé ou désactivé: {device_id}")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Erreur validation terminal ConfigManager: {e}")
            return None
    
    def get_system_settings(self) -> Dict[str, Any]:
        """
        Récupérer les paramètres système via ConfigManager
        """
        try:
            from app.services.config_manager import get_config_manager
            
            config_manager = get_config_manager(self.db_session)
            
            # Récupérer toutes les catégories pertinentes
            settings = {
                "attendance": config_manager.get_category('attendance', {}),
                "system": config_manager.get_category('system', {}),
                "biometric": config_manager.get_category('biometric', {}),
                "isup": config_manager.get_category('isup', {})
            }
            
            self.logger.info("✅ Paramètres système récupérés via ConfigManager")
            return settings
            
        except Exception as e:
            self.logger.error(f"❌ Erreur récupération paramètres: {e}")
            return {}
    
    def test_complete_flow(self) -> bool:
        """
        Tester le flux complet d'intégration
        """
        try:
            self.logger.info("🧪 Test flux complet d'intégration...")
            
            # 1. Initialiser le BiometricService
            if not self.initialize_biometric_service():
                return False
            
            # 2. Tester validation terminal
            terminal = self.validate_terminal_with_config_manager("HIK001")
            if not terminal:
                self.logger.warning("⚠️ Terminal HIK001 non trouvé (normal en test)")
            
            # 3. Tester récupération paramètres
            settings = self.get_system_settings()
            if not settings:
                self.logger.warning("⚠️ Paramètres système non récupérés (normal en test)")
            
            # 4. Créer un événement de test
            test_event = {
                "device_id": "HIK001",
                "card_number": "00000007",
                "timestamp": datetime.now(),
                "event_type": "check_in",
                "raw_xml": """<?xml version="1.0" encoding="UTF-8"?>
<AlarmInfo>
    <cardNumber>00000007</cardNumber>
    <deviceID>HIK001</deviceID>
    <time>2024-03-19 10:30:00</time>
    <eventType>check_in</eventType>
</AlarmInfo>"""
            }
            
            # 5. Traiter l'événement
            result = self.process_hikvision_event(test_event)
            
            if result.get("status") in ["success", "rejected"]:
                self.logger.info(f"✅ Événement traité: {result.get('status')}")
                return True
            else:
                self.logger.error(f"❌ Échec traitement événement: {result}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erreur test flux complet: {e}")
            return False
        finally:
            # Nettoyer la session DB
            if self.db_session:
                try:
                    self.db_session.close()
                except:
                    pass

class EnhancedHikvisionServer:
    """
    Serveur Hikvision amélioré avec intégration système existant
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.integration = HikvisionExistingIntegration()
        self.sdk_server = None
        
    def start_enhanced_server(self) -> bool:
        """Démarrer le serveur avec intégration complète"""
        try:
            self.logger.info("🚀 Démarrage serveur Hikvision amélioré...")
            
            # 1. Initialiser l'intégration
            if not self.integration.initialize_biometric_service():
                self.logger.error("❌ Échec initialisation intégration")
                return False
            
            # 2. Démarrer le serveur SDK simulé
            from hikvision_sdk_windows import HikvisionServer
            self.sdk_server = HikvisionServer()
            
            # 3. Remplacer le callback par la version intégrée
            original_callback = self.sdk_server.sdk_callback
            self.sdk_server.sdk_callback = self._enhanced_callback
            
            # 4. Démarrer le serveur
            if not self.sdk_server.start():
                return False
            
            self.logger.info("✅ Serveur Hikvision amélioré démarré")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur démarrage serveur amélioré: {e}")
            return False
    
    def _enhanced_callback(self, lCommand, pAlarmer, pAlarmInfo, dwBufLen, pUser):
        """
        Callback amélioré avec intégration BiometricService
        """
        try:
            # 1. Traiter avec le callback original
            original_result = self.sdk_server._process_async_event(pAlarmInfo.decode('utf-8'))
            
            # 2. Créer l'événement pour l'intégration
            from hikvision_sdk_windows import HikvisionCallbackProcessor
            processor = HikvisionCallbackProcessor(self.sdk_server.db_manager)
            
            event = processor.process_xml_event(pAlarmInfo.decode('utf-8'))
            if event:
                # 3. Traiter avec l'intégration système existant
                event_data = {
                    "device_id": event.device_id,
                    "card_number": event.card_number,
                    "timestamp": event.timestamp,
                    "event_type": event.event_type,
                    "raw_xml": event.raw_xml
                }
                
                result = self.integration.process_hikvision_event(event_data)
                self.logger.info(f"🔄 Intégration BiometricService: {result.get('status')}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur callback amélioré: {e}")
            return True
    
    def stop(self):
        """Arrêter le serveur amélioré"""
        try:
            if self.sdk_server:
                self.sdk_server.stop()
            self.logger.info("✅ Serveur amélioré arrêté")
        except Exception as e:
            self.logger.error(f"❌ Erreur arrêt serveur: {e}")

def main():
    """Point d'entrée principal"""
    logger.info("🚀 Démarrage intégration Hikvision avec système existant...")
    
    # Test de l'intégration
    integration = HikvisionExistingIntegration()
    
    try:
        # Test du flux complet
        if integration.test_complete_flow():
            logger.info("✅ Test d'intégration réussi")
            
            # Démarrer le serveur amélioré
            server = EnhancedHikvisionServer()
            if server.start_enhanced_server():
                logger.info("🎯 Serveur avec intégration complète démarré")
                logger.info("   - SDK Hikvision simulé")
                logger.info("   - BiometricService intégré")
                logger.info("   - ConfigManager utilisé")
                logger.info("   - Architecture Database-First")
                logger.info("   - Ctrl+C pour arrêter")
                
                # Boucle principale
                try:
                    import time
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    logger.info("🛑 Arrêt demandé")
                
                server.stop()
                return 0
            else:
                logger.error("❌ Échec démarrage serveur amélioré")
                return 1
        else:
            logger.error("❌ Échec test d'intégration")
            return 1
            
    except Exception as e:
        logger.error(f"❌ Erreur fatale: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
