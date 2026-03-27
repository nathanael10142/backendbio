#!/usr/bin/env python3
"""
Hikvision SDK Server - Version Windows Compatible
==================================================

Version spéciale pour Windows qui simule le SDK Hikvision
pour tester l'architecture complète sans le SDK natif
"""

import os
import sys
import time
import threading
from datetime import datetime
from typing import Optional, Dict, Any, Callable
import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
import xml.etree.ElementTree as ET
import random

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hikvision_sdk_windows.log', encoding='utf-8'),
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

class HikvisionSDKSimulator:
    """
    Simulateur SDK Hikvision pour Windows
    Remplace le vrai SDK pour les tests
    """
    
    def __init__(self):
        self.is_initialized = False
        self.callback_function = None
        self.is_running = False
        self.logger = logging.getLogger(f"{__name__}.Simulator")
        
    def load_hcnetsdk(self) -> bool:
        """Simulation chargement SDK"""
        try:
            self.logger.info("Simulation chargement SDK Hikvision...")
            time.sleep(0.1)  # Simuler temps de chargement
            self.logger.info("SDK simule charge avec succes")
            return True
        except Exception as e:
            self.logger.error(f"Erreur simulation SDK: {e}")
            return False
    
    def initialize_sdk(self) -> bool:
        """Simulation initialisation SDK"""
        try:
            if not self.load_hcnetsdk():
                return False
            
            self.logger.info("Simulation initialisation SDK...")
            time.sleep(0.1)
            self.is_initialized = True
            self.logger.info("SDK simule initialise")
            return True
        except Exception as e:
            self.logger.error(f"Erreur initialisation SDK: {e}")
            return False
    
    def setup_callback(self, callback_func: Callable) -> bool:
        """Configuration du callback simulé"""
        try:
            if not self.is_initialized:
                self.logger.error("SDK non initialise")
                return False
            
            self.callback_function = callback_func
            self.logger.info("Callback configure avec succes")
            return True
        except Exception as e:
            self.logger.error(f"Erreur configuration callback: {e}")
            return False
    
    def start_simulation(self):
        """Démarrer la simulation d'événements"""
        if not self.is_initialized or not self.callback_function:
            return
        
        self.is_running = True
        self.logger.info("Demarrage simulation evenements biométriques...")
        
        def simulate_events():
            terminals = ["HIK001", "HIK002"]
            cards = ["00000007", "00000008", "00000009", "00000010"]
            
            while self.is_running:
                try:
                    # Générer un événement aléatoire
                    device_id = random.choice(terminals)
                    card_number = random.choice(cards)
                    event_time = datetime.now()
                    event_type = random.choice(["check_in", "check_out"])
                    
                    # Créer XML simulé
                    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<AlarmInfo>
    <cardNumber>{card_number}</cardNumber>
    <deviceID>{device_id}</deviceID>
    <time>{event_time.strftime('%Y-%m-%d %H:%M:%S')}</time>
    <eventType>{event_type}</eventType>
</AlarmInfo>"""
                    
                    # Appeler le callback
                    self.callback_function(1, None, xml_content.encode('utf-8'), len(xml_content), None)
                    
                    # Attendre entre les événements
                    time.sleep(random.uniform(2, 5))
                    
                except Exception as e:
                    self.logger.error(f"Erreur simulation evenement: {e}")
                    time.sleep(1)
        
        # Démarrer dans un thread séparé
        simulation_thread = threading.Thread(target=simulate_events, daemon=True)
        simulation_thread.start()
    
    def stop_simulation(self):
        """Arrêter la simulation"""
        self.is_running = False
        self.logger.info("Simulation arretee")
    
    def cleanup(self):
        """Nettoyage des ressources"""
        self.stop_simulation()
        self.logger.info("SDK simule nettoye")

class BiometricDatabaseManager:
    """
    Gestionnaire de base de données pour les terminaux biométriques
    Version compatible avec l'architecture existante
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.DBManager")
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
        
    def validate_terminal(self, device_id: str) -> Optional[Dict[str, Any]]:
        """Valider qu'un terminal existe dans la base de données"""
        try:
            # Vérifier le cache
            cache_key = f"terminal_{device_id}"
            if cache_key in self.cache:
                cached_data, timestamp = self.cache[cache_key]
                if (datetime.now() - timestamp).seconds < self.cache_ttl:
                    self.logger.debug(f"Terminal {device_id} depuis cache")
                    return cached_data
            
            # Base de données simulée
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
                # Mettre en cache
                self.cache[cache_key] = (terminal, datetime.now())
                self.logger.info(f"Terminal valide: {device_id} - {terminal['name']}")
                return terminal
            else:
                self.logger.warning(f"Terminal non trouve ou desactive: {device_id}")
                return None
                
        except Exception as e:
            self.logger.error(f"Erreur validation terminal {device_id}: {e}")
            return None
    
    def find_employee_by_card(self, card_number: str) -> Optional[Dict[str, Any]]:
        """Trouver un employé par numéro de carte"""
        try:
            # Base de données simulée
            employees = {
                "00000007": {
                    "id": "uuid-employee-1",
                    "name": "Nathanael Test",
                    "department": "IT",
                    "biometric_id": "00000007",
                    "email": "nathanael@test.com",
                    "is_active": True
                },
                "00000008": {
                    "id": "uuid-employee-2",
                    "name": "Alice Test",
                    "department": "RH",
                    "biometric_id": "00000008",
                    "email": "alice@test.com",
                    "is_active": True
                },
                "00000009": {
                    "id": "uuid-employee-3",
                    "name": "Bob Test",
                    "department": "Finance",
                    "biometric_id": "00000009",
                    "email": "bob@test.com",
                    "is_active": True
                },
                "00000010": {
                    "id": "uuid-employee-4",
                    "name": "Carol Test",
                    "department": "Operations",
                    "biometric_id": "00000010",
                    "email": "carol@test.com",
                    "is_active": True
                }
            }
            
            employee = employees.get(card_number)
            if employee and employee.get("is_active", False):
                self.logger.info(f"Employe trouve: {employee['name']} ({card_number})")
                return employee
            else:
                self.logger.warning(f"Employe non trouve ou inactif: {card_number}")
                return None
                
        except Exception as e:
            self.logger.error(f"Erreur recherche employe {card_number}: {e}")
            return None
    
    def store_attendance(self, event: TerminalEvent, employee: Dict[str, Any], terminal: Dict[str, Any]) -> bool:
        """Enregistrer le pointage en base de données"""
        try:
            self.logger.info(f"Enregistrement pointage: {employee['name']} -> {terminal['name']}")
            self.logger.info(f"   Heure: {event.timestamp}")
            self.logger.info(f"   Terminal: {terminal['location']} ({terminal['campus']})")
            self.logger.info(f"   Type: {event.event_type}")
            
            # Simuler enregistrement en base
            time.sleep(0.01)  # Simuler latence DB
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur enregistrement pointage: {e}")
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
            
            event = TerminalEvent(
                device_id=device_id,
                card_number=card_no,
                timestamp=timestamp,
                event_type=event_type,
                raw_xml=xml_content
            )
            
            self.logger.info(f"Evenement recu: {card_no} sur {device_id} a {timestamp}")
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
    
    def handle_event(self, event: TerminalEvent) -> bool:
        """Gestionnaire principal d'événements avec validation Database-First"""
        try:
            # 1. Valider le terminal en base
            terminal = self.db_manager.validate_terminal(event.device_id)
            if not terminal:
                self.logger.warning(f"Terminal rejeté: {event.device_id}")
                return False
            
            event.terminal_info = terminal
            
            # 2. Trouver l'employé par carte
            employee = self.db_manager.find_employee_by_card(event.card_number)
            if not employee:
                self.logger.warning(f"Employe rejeté: {event.card_number}")
                return False
            
            # 3. Enregistrer le pointage
            success = self.db_manager.store_attendance(event, employee, terminal)
            
            if success:
                self.logger.info(
                    f"Pointage valide: {employee['name']} -> "
                    f"{terminal['location']} ({terminal['campus']})"
                )
                return True
            else:
                self.logger.error(f"Echec enregistrement pointage")
                return False
                
        except Exception as e:
            self.logger.error(f"Erreur traitement événement: {e}")
            return False

class HikvisionServer:
    """
    Serveur principal Hikvision SDK
    Orchestration complète des composants
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.sdk_manager = HikvisionSDKSimulator()  # Utiliser le simulateur
        self.db_manager = BiometricDatabaseManager()
        self.callback_processor = HikvisionCallbackProcessor(self.db_manager)
        self.is_running = False
        
    def start(self) -> bool:
        """Démarrage du serveur SDK"""
        try:
            self.logger.info("Demarrage serveur Hikvision SDK...")
            
            # 1. Initialiser le SDK
            if not self.sdk_manager.initialize_sdk():
                return False
            
            # 2. Configurer le callback intelligent
            if not self.sdk_manager.setup_callback(self.sdk_callback):
                return False
            
            self.is_running = True
            self.logger.info("Serveur Hikvision SDK demarre")
            
            # 3. Démarrer la simulation
            self.sdk_manager.start_simulation()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur demarrage serveur: {e}")
            return False
    
    def stop(self):
        """Arrêt propre du serveur"""
        try:
            self.is_running = False
            self.sdk_manager.cleanup()
            self.callback_processor.processing_pool.shutdown()
            self.logger.info("Serveur arrete")
        except Exception as e:
            self.logger.error(f"Erreur arret serveur: {e}")
    
    def sdk_callback(self, lCommand, pAlarmer, pAlarmInfo, dwBufLen, pUser):
        """
        Callback SDK Hikvision - Point d'entrée principal
        """
        try:
            # 1. Extraire le contenu XML du buffer
            if isinstance(pAlarmInfo, bytes):
                xml_content = pAlarmInfo.decode('utf-8')
            else:
                xml_content = pAlarmInfo.decode('utf-8')
            
            # 2. Traiter en asynchrone pour ne pas bloquer le SDK
            self.callback_processor.processing_pool.submit(
                self._process_async_event, xml_content
            )
            
            return True  # Indiquer au SDK que l'événement est traité
            
        except Exception as e:
            self.logger.error(f"Erreur callback SDK: {e}")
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
            self.logger.error(f"Erreur traitement asynchrone: {e}")

def main():
    """Point d'entrée principal"""
    server = HikvisionServer()
    
    try:
        # Démarrer le serveur
        if not server.start():
            logger.error("Echec demarrage serveur")
            return 1
        
        logger.info("Serveur en ecoute des événements biométriques...")
        logger.info("   - SDK Hikvision simule")
        logger.info("   - Callback intelligent actif") 
        logger.info("   - Validation Database-First")
        logger.info("   - Multi-terminal supporte")
        logger.info("   - Simulation evenements active")
        logger.info("   - Ctrl+C pour arrêter")
        
        # Boucle principale
        while server.is_running:
            try:
                time.sleep(1)
            except KeyboardInterrupt:
                break
        
    except KeyboardInterrupt:
        logger.info("Arret demande")
    except Exception as e:
        logger.error(f"Erreur fatale: {e}")
        return 1
    finally:
        server.stop()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
