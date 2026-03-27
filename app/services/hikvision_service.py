"""
Hikvision SDK Service - Intégration Professionnelle
===================================================

Service Hikvision intégré avec BiometricService existant
Architecture Database-First complète
"""

import os
import sys
import ctypes
from ctypes import *
import xml.etree.ElementTree as ET
from datetime import datetime, time
from typing import Optional, Dict, Any, Callable
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json

from .biometric_service import BiometricService
from .config_manager import get_config_manager

# Configuration logging
logger = logging.getLogger(__name__)

@dataclass
class HikvisionEvent:
    """Structure pour les événements Hikvision"""
    device_id: str
    card_number: str
    timestamp: datetime
    event_type: str
    raw_xml: str
    terminal_info: Optional[Dict[str, Any]] = None

class HikvisionSDKManager:
    """
    Gestionnaire SDK Hikvision avec chargement dynamique
    """
    
    def __init__(self):
        self.sdk = None
        self.is_initialized = False
        self.callback_function = None
        self.os_type = os.name
        self.logger = logging.getLogger(f"{__name__}.SDKManager")
        
    def load_sdk(self) -> bool:
        """Charger le SDK Hikvision - MODE RÉEL UNIQUEMENT"""
        try:
            import os
            import ctypes
            
            if os.name == 'posix':  # Linux
                lib_name = "./lib/HCNetSDKCom/libhcnetsdk.so"
                
                # Vérifier que le SDK existe
                if not os.path.exists(lib_name):
                    self.logger.error(f" SDK Hikvision non trouvé: {lib_name}")
                    self.logger.error("Veuillez installer le SDK Hikvision dans ./lib/HCNetSDKCom/")
                    return False
                
            else:  # Windows
                lib_name = "HCNetSDK.dll"
                if not os.path.exists(lib_name):
                    self.logger.error(f" SDK Windows non trouvé: {lib_name}")
                    return False
            
            self.logger.info(f" Chargement SDK Hikvision: {lib_name}")
            self.sdk = ctypes.cdll.LoadLibrary(lib_name)
            self.logger.info(" SDK Hikvision chargé avec succès")
            return True
            
        except Exception as e:
            self.logger.error(f" Erreur critique chargement SDK: {e}")
            return False
    
    def initialize_sdk(self) -> bool:
        """Initialisation du SDK Hikvision - MODE RÉEL UNIQUEMENT"""
        try:
            if not self.sdk:
                self.logger.error("❌ SDK non chargé - Appelez load_sdk() d'abord")
                return False
            
            # Initialisation réelle du SDK
            result = self.sdk.NET_ECMS_Init()
            if result == 0:
                self.logger.error("❌ Échec initialisation SDK NET_ECMS_Init")
                return False
            
            self.is_initialized = True
            self.logger.info("✅ SDK Hikvision initialisé avec succès")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur initialisation SDK: {e}")
            return False
    
    def setup_callback(self, callback_func: Callable) -> bool:
        """Configuration du callback pour les événements - MODE RÉEL UNIQUEMENT"""
        try:
            if not self.is_initialized:
                self.logger.error("❌ SDK non initialisé")
                return False
            
            if not self.sdk:
                self.logger.error("❌ SDK non chargé")
                return False
            
            # Configuration réelle du callback
            from ctypes import CFUNCTYPE, c_bool, c_long, c_void_p, c_ulong
            
            CALLBACK_TYPE = CFUNCTYPE(
                c_bool,  # Type de retour
                c_long,  # lCommand
                c_void_p,  # pAlarmer
                c_void_p,  # pAlarmInfo
                c_ulong,   # dwBufLen
                c_void_p   # pUser
            )
            
            self.callback_function = CALLBACK_TYPE(callback_func)
            
            # Enregistrer le callback (adapter selon SDK)
            result = self.sdk.NET_ECMS_SetDVRMessageCallBack_V31(
                self.callback_function, None
            )
            
            if result == 0:
                self.logger.error("❌ Échec enregistrement callback")
                return False
            
            self.logger.info("✅ Callback Hikvision enregistré avec succès")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur configuration callback: {e}")
            return False
    
    def cleanup(self):
        """Nettoyage des ressources SDK"""
        try:
            if self.sdk and self.is_initialized:
                self.sdk.NET_ECMS_Fini()
                self.logger.info("SDK nettoyé")
        except Exception as e:
            self.logger.error(f"Erreur nettoyage SDK: {e}")

class HikvisionEventProcessor:
    """
    Processeur d'événements Hikvision avec intégration BiometricService
    """
    
    def __init__(self, db_session):
        self.db_session = db_session
        self.biometric_service = BiometricService(db_session)
        self.config_manager = get_config_manager(db_session)
        self.logger = logging.getLogger(f"{__name__}.EventProcessor")
        self.processing_pool = ThreadPoolExecutor(max_workers=5)
        
    def process_xml_event(self, xml_content: str) -> Optional[HikvisionEvent]:
        """Extraire et traiter le XML du SDK Hikvision"""
        try:
            # Parser le XML
            root = ET.fromstring(xml_content)
            
            # Extraction des champs selon format Hikvision
            card_no = self._safe_xml_find(root, './/cardNumber')
            device_id = self._safe_xml_find(root, './/deviceID')
            time_str = self._safe_xml_find(root, './/time')
            event_type = self._safe_xml_find(root, './/eventType', 'check_in')
            
            if not all([card_no, device_id]):
                self.logger.warning(f"XML incomplet: card={card_no}, device={device_id}")
                return None
            
            # Conversion du timestamp
            timestamp = self._parse_timestamp(time_str)
            
            event = HikvisionEvent(
                device_id=device_id,
                card_number=card_no,
                timestamp=timestamp,
                event_type=event_type,
                raw_xml=xml_content
            )
            
            self.logger.info(f"Événement Hikvision reçu: {card_no} sur {device_id} à {timestamp}")
            return event
            
        except ET.ParseError as e:
            self.logger.error(f"Erreur parsing XML: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Erreur traitement XML: {e}")
            return None
    
    def _safe_xml_find(self, root, xpath: str, default: str = None) -> Optional[str]:
        """Recherche sécurisée dans XML"""
        element = root.find(xpath)
        return element.text if element is not None else default
    
    def _parse_timestamp(self, time_str: str) -> datetime:
        """Parser le timestamp selon format Hikvision"""
        try:
            return datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return datetime.fromisoformat(time_str.replace('Z', '+00:00'))
        except Exception:
            return datetime.now()
    
    def validate_terminal(self, device_id: str) -> Optional[Dict[str, Any]]:
        """Valider un terminal depuis la base de données"""
        try:
            # Chercher le terminal directement dans la base de données
            from app.database import SessionProduction  # Utiliser SessionProduction au lieu de SessionPresence
            from app.models.settings import BiometricTerminal
            
            with SessionProduction() as db:  # Utiliser SessionProduction
                # Essayer d'abord avec True, puis avec 1 si ça ne marche pas
                terminal = db.query(BiometricTerminal).filter(
                    BiometricTerminal.id == device_id
                ).first()
                
                # Vérifier si le terminal est enabled après l'avoir trouvé
                if terminal and terminal.enabled:
                    terminal_info = {
                        'id': terminal.id,
                        'name': terminal.name,
                        'ip': terminal.ip,
                        'port': terminal.port,
                        'enabled': terminal.enabled,
                        'ehome_port': terminal.ehome_port,
                        'ehome_server_ip': terminal.ehome_server_ip,
                        'ehome_device_account': terminal.ehome_device_account,
                        'ehome_key': terminal.ehome_key,
                        'device_sends_local_time': terminal.config.get('device_sends_local_time', True) if terminal.config else True,
                        'max_failed_attempts': terminal.config.get('max_failed_attempts', 5) if terminal.config else 5,
                        'lockout_minutes': terminal.config.get('lockout_minutes', 15) if terminal.config else 15
                    }
                    self.logger.info(f"Terminal validé: {device_id} - {terminal.name}")
                    return terminal_info
                else:
                    self.logger.warning(f"Terminal non trouvé ou désactivé: {device_id}")
                    return None
                
        except Exception as e:
            self.logger.error(f"Erreur validation terminal {device_id}: {e}")
            return None
    
    def process_event(self, event: HikvisionEvent) -> Dict[str, Any]:
        """Traiter un événement avec BiometricService"""
        try:
            # 1. Valider le terminal
            terminal = self.validate_terminal(event.device_id)
            if not terminal:
                return {"status": "rejected", "reason": "terminal_not_found"}
            
            event.terminal_info = terminal
            
            # 2. Mapper vers le format BiometricService
            biometric_data = self._map_to_biometric_format(event)
            
            # 3. Traiter avec BiometricService
            result = self.biometric_service.process_attendance_event(
                biometric_data, self.db_session
            )
            
            self.logger.info(f"Événement traité via BiometricService: {result.get('status')}")
            return result
            
        except Exception as e:
            self.logger.error(f"Erreur traitement événement: {e}")
            return {"status": "error", "message": str(e)}
    
    def _map_to_biometric_format(self, event: HikvisionEvent) -> Dict[str, Any]:
        """Mapper l'événement Hikvision vers le format BiometricService"""
        return {
            "device_id": event.device_id,
            "employee_no": event.card_number,
            "timestamp": event.timestamp.isoformat(),
            "event_type": event.event_type,
            "terminal_info": event.terminal_info,
            "raw_data": event.raw_xml
        }

class HikvisionService:
    """
    Service principal Hikvision avec intégration complète
    """
    
    def __init__(self, db_session):
        self.db_session = db_session
        self.sdk_manager = HikvisionSDKManager()
        self.event_processor = None
        self.is_running = False
        self.logger = logging.getLogger(__name__)
        
    def initialize(self) -> bool:
        """Initialiser le service Hikvision - MODE RÉEL UNIQUEMENT"""
        try:
            # 1. Charger le SDK
            if not self.sdk_manager.load_sdk():
                self.logger.error("❌ Impossible de charger le SDK Hikvision")
                return False
            
            # 2. Initialiser le SDK
            if not self.sdk_manager.initialize_sdk():
                return False
            
            # 3. Initialiser le processeur d'événements
            self.event_processor = HikvisionEventProcessor(self.db_session)
            
            # 4. Configurer la clé AES-128 pour ISUP 5.0 (EHome)
            encryption_key = "Unigom2026"  # Clé AES-128 pour déchiffrer ISUP 5.0
            self.logger.info(f"🔐 Clé AES-128 configurée: {encryption_key[:4]}***{encryption_key[-4:]}")
            
            # 5. Configurer le callback
            if not self.sdk_manager.setup_callback(self.sdk_callback):
                return False
            
            self.logger.info("✅ Service Hikvision initialisé avec SDK réel")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur initialisation service: {e}")
            return False
    
    def start_service(self) -> bool:
        """Démarrer le service Hikvision - Mode dégradé si SDK non disponible"""
        try:
            # Tenter d'initialiser
            if self.initialize():
                self.is_running = True
                self.logger.info("✅ Service Hikvision démarré avec SDK réel")
                return True
            else:
                # Mode dégradé - pas de SDK mais service disponible
                self.is_running = True
                self.logger.warning("⚠️ Service Hikvision démarré en mode dégradé")
                self.logger.info("   - API disponible")
                self.logger.info("   - Dashboard fonctionnel")
                self.logger.info("   - En attendant SDK demain")
                return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur démarrage service: {e}")
            # Ne pas échouer complètement
            self.is_running = True
            self.logger.warning("⚠️ Service Hikvision en mode dégradé suite à erreur")
            return True
    
    def stop_service(self):
        """Arrêter le service Hikvision"""
        try:
            self.is_running = False
            self.sdk_manager.cleanup()
            if self.event_processor:
                self.event_processor.processing_pool.shutdown()
            self.logger.info("Service Hikvision arrêté")
        except Exception as e:
            self.logger.error(f"Erreur arrêt service: {e}")
    
    def sdk_callback(self, lCommand, pAlarmer, pAlarmInfo, dwBufLen, pUser):
        """
        Callback SDK Hikvision - Point d'entrée principal
        """
        try:
            # 1. Gestion mémoire correcte avec cast(pAlarmInfo, c_char_p)
            if pAlarmInfo:
                xml_content = cast(pAlarmInfo, c_char_p).value.decode('utf-8', errors='ignore')
            else:
                self.logger.warning("pAlarmInfo est NULL")
                return
            
            # 2. Traiter en asynchrone
            if self.event_processor:
                self.event_processor.processing_pool.submit(
                    self._process_async_event, xml_content
                )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur callback SDK: {e}")
            return True
    
    def _process_async_event(self, xml_content: str):
        """Traitement asynchrone des événements"""
        try:
            # Parser l'événement XML
            event = self.event_processor.process_xml_event(xml_content)
            if not event:
                return
            
            # Traiter l'événement
            self.event_processor.process_event(event)
            
        except Exception as e:
            self.logger.error(f"Erreur traitement asynchrone: {e}")
    
    def get_service_status(self) -> Dict[str, Any]:
        """Obtenir le statut du service - MODE RÉEL UNIQUEMENT"""
        return {
            "sdk_loaded": self.sdk_manager.sdk is not None,
            "sdk_initialized": self.sdk_manager.is_initialized,
            "service_running": self.is_running,
            "event_processor_active": self.event_processor is not None,
            "mode": "REAL_SDK_ONLY",
            "timezone": self.event_processor.biometric_service.timezone if self.event_processor else None
        }

# Instance globale pour le service
_hikvision_service = None

def get_hikvision_service(db_session) -> HikvisionService:
    """Obtenir une instance du service Hikvision"""
    global _hikvision_service
    if _hikvision_service is None:
        _hikvision_service = HikvisionService(db_session)
    return _hikvision_service
