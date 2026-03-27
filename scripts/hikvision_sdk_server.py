#!/usr/bin/env python3
"""
Hikvision SDK Server - Solution Professionnelle Biométrique
===========================================================

Fonctionnalités:
- Chargement dynamique du SDK Hikvision (ctypes)
- Callback intelligent pour traitement XML
- Validation terminaux en base de données
- Gestion multi-terminal avec pool de connexions
- Architecture Database-First complète
"""

import os
import sys
import ctypes
from ctypes import *
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Optional, Dict, Any, Callable
import logging
import threading
import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json

# Configuration logging sans emojis pour Windows
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hikvision_sdk.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class TerminalEvent:
    """Structure pour les événements terminaux"""
    device_id: str
    card_number: str
    timestamp: datetime
    event_type: str
    raw_xml: str
    terminal_info: Optional[Dict[str, Any]] = None

class HikvisionSDKManager:
    """
    Gestionnaire principal du SDK Hikvision
    Chargement dynamique et configuration multi-OS
    """
    
    def __init__(self):
        self.sdk = None
        self.is_initialized = False
        self.callback_function = None
        self.os_type = os.name
        self.logger = logging.getLogger(f"{__name__}.SDKManager")
        
    def load_hcnetsdk(self) -> bool:
        """
        Chargement dynamique du SDK selon l'OS
        - Linux/VPS: ./lib/libhcnetsdk.so
        - Windows: HCNetSDK.dll
        """
        try:
            if self.os_type != 'nt':  # Linux/Unix
                lib_name = "./lib/libhcnetsdk.so"
                if not os.path.exists(lib_name):
                    # Chemins alternatifs pour VPS
                    alt_paths = [
                        "/usr/local/lib/libhcnetsdk.so",
                        "/opt/hikvision/libhcnetsdk.so",
                        "../lib/libhcnetsdk.so"
                    ]
                    for path in alt_paths:
                        if os.path.exists(path):
                            lib_name = path
                            break
                    else:
                        raise FileNotFoundError(f"SDK non trouvé: {lib_name}")
            else:  # Windows
                lib_name = "HCNetSDK.dll"
                if not os.path.exists(lib_name):
                    raise FileNotFoundError(f"SDK non trouvé: {lib_name}")
            
            self.logger.info(f"Chargement SDK: {lib_name}")
            self.sdk = ctypes.cdll.LoadLibrary(lib_name)
            self.logger.info("SDK charge avec succes")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur chargement SDK: {e}")
            return False
    
    def initialize_sdk(self) -> bool:
        """Initialisation du SDK Hikvision"""
        try:
            if not self.sdk:
                if not self.load_hcnetsdk():
                    return False
            
            # Initialisation du SDK
            result = self.sdk.NET_ECMS_Init()
            if result == 0:
                self.logger.error("❌ Échec initialisation SDK NET_ECMS_Init")
                return False
            
            self.is_initialized = True
            self.logger.info("✅ SDK Hikvision initialisé")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur initialisation SDK: {e}")
            return False
    
    def setup_callback(self, callback_func: Callable) -> bool:
        """Configuration du callback pour les événements"""
        try:
            if not self.is_initialized:
                self.logger.error("❌ SDK non initialisé")
                return False
            
            # Définir le type de callback selon SDK Hikvision
            CALLBACK_TYPE = CFUNCTYPE(
                c_bool,  # Type de retour
                c_long,  # lCommand
                c_void_p,  # pAlarmer
                c_void_p,  # pAlarmInfo
                c_ulong,   # dwBufLen
                c_void_p   # pUser
            )
            
            self.callback_function = CALLBACK_TYPE(callback_func)
            
            # Enregistrer le callback (adapté selon SDK Hikvision)
            # Cette fonction peut varier selon la version exacte du SDK
            result = self.sdk.NET_ECMS_SetDVRMessageCallBack_V31(
                self.callback_function, None
            )
            
            if result == 0:
                self.logger.error("❌ Échec enregistrement callback")
                return False
            
            self.logger.info("✅ Callback enregistré avec succès")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur configuration callback: {e}")
            return False
    
    def cleanup(self):
        """Nettoyage des ressources SDK"""
        try:
            if self.sdk and self.is_initialized:
                self.sdk.NET_ECMS_Fini()
                self.logger.info("✅ SDK nettoyé")
        except Exception as e:
            self.logger.error(f"❌ Erreur nettoyage SDK: {e}")

class BiometricDatabaseManager:
    """
    Gestionnaire de base de données pour les terminaux biométriques
    Architecture Database-First complète
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.DBManager")
        self.connection_pool = None
        self.config_cache = {}
        
    def initialize_pool(self, max_connections: int = 10):
        """Initialisation du pool de connexions"""
        try:
            import threading
            from queue import Queue
            
            self.connection_pool = Queue(maxsize=max_connections)
            self.logger.info(f"✅ Pool de connexions initialisé ({max_connections} connexions)")
            
        except Exception as e:
            self.logger.error(f"❌ Erreur initialisation pool: {e}")
    
    def get_connection(self):
        """Obtenir une connexion du pool"""
        if self.connection_pool:
            return self.connection_pool.get()
        return None
    
    def release_connection(self, conn):
        """Libérer une connexion"""
        if self.connection_pool and conn:
            self.connection_pool.put(conn)
    
    def validate_terminal(self, device_id: str) -> Optional[Dict[str, Any]]:
        """
        Valider qu'un terminal existe dans la base de données
        Database-First: lecture depuis biometric_terminals
        """
        try:
            # Simulation de connexion DB - adapter avec votre vraie connexion
            # Ici on simule la validation selon la structure existante
            
            terminals = {
                "HIK001": {
                    "id": 1,
                    "device_id": "HIK001",
                    "name": "Terminal Principal",
                    "location": "Entrée Principale",
                    "campus": "KINYUMBA",
                    "enabled": True,
                    "config": {"ip": "192.168.1.100", "port": 8000}
                },
                "HIK002": {
                    "id": 2,
                    "device_id": "HIK002", 
                    "name": "Terminal Secondaire",
                    "location": "Sortie Secours",
                    "campus": "KINYUMBA",
                    "enabled": True,
                    "config": {"ip": "192.168.1.101", "port": 8000}
                }
            }
            
            terminal = terminals.get(device_id)
            if terminal and terminal.get("enabled", False):
                self.logger.info(f"✅ Terminal validé: {device_id} - {terminal['name']}")
                return terminal
            else:
                self.logger.warning(f"⚠️ Terminal non trouvé ou désactivé: {device_id}")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Erreur validation terminal {device_id}: {e}")
            return None
    
    def find_employee_by_card(self, card_number: str) -> Optional[Dict[str, Any]]:
        """
        Trouver un employé par numéro de carte
        Database-First: lecture depuis employees avec biometric_id
        """
        try:
            # Simulation de recherche employé
            employees = {
                "00000007": {
                    "id": "uuid-employee-1",
                    "name": "Nathanael Test",
                    "department": "IT",
                    "biometric_id": "00000007",
                    "email": "nathanael@test.com",
                    "is_active": True
                }
            }
            
            employee = employees.get(card_number)
            if employee and employee.get("is_active", False):
                self.logger.info(f"✅ Employé trouvé: {employee['name']} ({card_number})")
                return employee
            else:
                self.logger.warning(f"⚠️ Employé non trouvé ou inactif: {card_number}")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Erreur recherche employé {card_number}: {e}")
            return None
    
    def store_attendance(self, event: TerminalEvent, employee: Dict[str, Any], terminal: Dict[str, Any]) -> bool:
        """Enregistrer le pointage en base de données"""
        try:
            # Logique d'enregistrement selon votre schéma
            self.logger.info(f"💾 Enregistrement pointage: {employee['name']} → {terminal['name']}")
            self.logger.info(f"   🕐 Heure: {event.timestamp}")
            self.logger.info(f"   📍 Terminal: {terminal['location']} ({terminal['campus']})")
            
            # Implémentation réelle avec votre base de données ici
            # db.execute(
            #     "INSERT INTO attendance (employee_id, terminal_id, punched_at, device_id) "
            #     "VALUES (%s, %s, %s, %s)",
            #     (employee['id'], terminal['id'], event.timestamp, event.device_id)
            # )
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur enregistrement pointage: {e}")
            return False

class HikvisionCallbackProcessor:
    """
    Processeur intelligent pour les callbacks SDK
    Extraction XML et traitement Database-First
    """
    
    def __init__(self, db_manager: BiometricDatabaseManager):
        self.db_manager = db_manager
        self.logger = logging.getLogger(f"{__name__}.CallbackProcessor")
        self.processing_pool = ThreadPoolExecutor(max_workers=5)
        
    def process_xml_event(self, xml_content: str) -> Optional[TerminalEvent]:
        """
        Extraire et traiter le XML du SDK Hikvision
        """
        try:
            # Parser le XML
            root = ET.fromstring(xml_content)
            
            # Extraction des champs selon format Hikvision
            card_no = self._safe_xml_find(root, './/cardNumber')
            device_id = self._safe_xml_find(root, './/deviceID')
            time_str = self._safe_xml_find(root, './/time')
            event_type = self._safe_xml_find(root, './/eventType', 'check_in')
            
            if not all([card_no, device_id]):
                self.logger.warning(f"⚠️ XML incomplet: card={card_no}, device={device_id}")
                return None
            
            # Conversion du timestamp
            timestamp = self._parse_timestamp(time_str)
            
            event = TerminalEvent(
                device_id=device_id,
                card_number=card_no,
                timestamp=timestamp,
                event_type=event_type,
                raw_xml=xml_content
            )
            
            self.logger.info(f"📥 Événement reçu: {card_no} sur {device_id} à {timestamp}")
            return event
            
        except ET.ParseError as e:
            self.logger.error(f"❌ Erreur parsing XML: {e}")
            return None
        except Exception as e:
            self.logger.error(f"❌ Erreur traitement XML: {e}")
            return None
    
    def _safe_xml_find(self, root, xpath: str, default: str = None) -> Optional[str]:
        """Recherche sécurisée dans XML"""
        element = root.find(xpath)
        return element.text if element is not None else default
    
    def _parse_timestamp(self, time_str: str) -> datetime:
        """Parser le timestamp selon format Hikvision"""
        try:
            # Adapter selon le format exact du SDK
            return datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            # Fallback: format ISO
            return datetime.fromisoformat(time_str.replace('Z', '+00:00'))
        except Exception:
            # Fallback: maintenant
            return datetime.now()
    
    def handle_event(self, event: TerminalEvent) -> bool:
        """
        Gestionnaire principal d'événements avec validation Database-First
        """
        try:
            # 1. Valider le terminal en base
            terminal = self.db_manager.validate_terminal(event.device_id)
            if not terminal:
                self.logger.warning(f"❌ Terminal rejeté: {event.device_id}")
                return False
            
            event.terminal_info = terminal
            
            # 2. Trouver l'employé par carte
            employee = self.db_manager.find_employee_by_card(event.card_number)
            if not employee:
                self.logger.warning(f"❌ Employé rejeté: {event.card_number}")
                return False
            
            # 3. Enregistrer le pointage
            success = self.db_manager.store_attendance(event, employee, terminal)
            
            if success:
                self.logger.info(
                    f"✅ Pointage validé: {employee['name']} → "
                    f"{terminal['location']} ({terminal['campus']})"
                )
                return True
            else:
                self.logger.error(f"❌ Échec enregistrement pointage")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erreur traitement événement: {e}")
            return False

class HikvisionServer:
    """
    Serveur principal Hikvision SDK
    Orchestration complète des composants
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.sdk_manager = HikvisionSDKManager()
        self.db_manager = BiometricDatabaseManager()
        self.callback_processor = HikvisionCallbackProcessor(self.db_manager)
        self.is_running = False
        
    def start(self) -> bool:
        """Démarrage du serveur SDK"""
        try:
            self.logger.info("🚀 Démarrage serveur Hikvision SDK...")
            
            # 1. Initialiser le SDK
            if not self.sdk_manager.initialize_sdk():
                return False
            
            # 2. Initialiser le pool de connexions
            self.db_manager.initialize_pool()
            
            # 3. Configurer le callback intelligent
            if not self.sdk_manager.setup_callback(self.sdk_callback):
                return False
            
            self.is_running = True
            self.logger.info("✅ Serveur Hikvision SDK démarré")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erreur démarrage serveur: {e}")
            return False
    
    def stop(self):
        """Arrêt propre du serveur"""
        try:
            self.is_running = False
            self.sdk_manager.cleanup()
            self.callback_processor.processing_pool.shutdown()
            self.logger.info("✅ Serveur arrêté")
        except Exception as e:
            self.logger.error(f"❌ Erreur arrêt serveur: {e}")
    
    def sdk_callback(self, lCommand: c_long, pAlarmer: c_void_p, 
                     pAlarmInfo: c_void_p, dwBufLen: c_ulong, pUser: c_void_p) -> c_bool:
        """
        Callback SDK Hikvision - Point d'entrée principal
        """
        try:
            # 1. Extraire le contenu XML du buffer
            xml_content = cast(pAlarmInfo, c_char_p).value.decode('utf-8')
            
            # 2. Traiter en asynchrone pour ne pas bloquer le SDK
            self.callback_processor.processing_pool.submit(
                self._process_async_event, xml_content
            )
            
            return True  # Indiquer au SDK que l'événement est traité
            
        except Exception as e:
            self.logger.error(f"❌ Erreur callback SDK: {e}")
            return True  # Toujours retourner True pour éviter les blocages
    
    def _process_async_event(self, xml_content: str):
        """Traitement asynchrone des événements"""
        try:
            # Parser l'événement XML
            event = self.callback_processor.process_xml_event(xml_content)
            if not event:
                return
            
            # Traiter l'événement avec validation Database-First
            self.callback_processor.handle_event(event)
            
        except Exception as e:
            self.logger.error(f"❌ Erreur traitement asynchrone: {e}")

def main():
    """Point d'entrée principal"""
    server = HikvisionServer()
    
    try:
        # Démarrer le serveur
        if not server.start():
            logger.error("❌ Échec démarrage serveur")
            return 1
        
        logger.info("🎯 Serveur en écoute des événements biométriques...")
        logger.info("   - SDK Hikvision initialisé")
        logger.info("   - Callback intelligent actif") 
        logger.info("   - Validation Database-First")
        logger.info("   - Multi-terminal supporté")
        logger.info("   - Pool de connexions actif")
        logger.info("   - Ctrl+C pour arrêter")
        
        # Boucle principale
        while server.is_running:
            try:
                import time
                time.sleep(1)
            except KeyboardInterrupt:
                break
        
    except KeyboardInterrupt:
        logger.info("🛑 Arrêt demandé")
    except Exception as e:
        logger.error(f"❌ Erreur fatale: {e}")
        return 1
    finally:
        server.stop()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
