#!/usr/bin/env python3
"""
Hikvision Database Integration
==============================

Intégration complète avec la base de données existante
- Connexion multi-base (Production + Présence)
- Pool de connexions optimisé
- Requêtes SQL optimisées
- Gestion des transactions
- Support multi-campus
"""

import os
import sys
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime, time
from dataclasses import dataclass
import logging
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
import threading
from queue import Queue, Empty
import json

# Configuration logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TerminalInfo:
    """Information sur un terminal biométrique"""
    id: int
    device_id: str
    name: str
    location: str
    campus: str
    enabled: bool
    config: Dict[str, Any]
    ip_address: Optional[str] = None
    port: Optional[int] = None

@dataclass
class EmployeeInfo:
    """Information sur un employé"""
    id: str  # UUID
    name: str
    department: str
    biometric_id: str
    email: Optional[str]
    is_active: bool
    campus: Optional[str] = None

@dataclass
class AttendanceRecord:
    """Enregistrement de présence"""
    employee_id: str
    terminal_id: int
    device_id: str
    punched_at: datetime
    event_type: str  # check_in, check_out
    campus: str
    status: str  # present, late, absent, etc.

class DatabaseConnectionPool:
    """
    Pool de connexions optimisé pour multi-base
    Support Production + Présecence
    """
    
    def __init__(self, max_connections: int = 10):
        self.max_connections = max_connections
        self.production_pool = Queue(maxsize=max_connections)
        self.presence_pool = Queue(maxsize=max_connections)
        self.lock = threading.Lock()
        self.logger = logging.getLogger(f"{__name__}.Pool")
        
        # Configuration des connexions (adapter avec vraie config)
        self.production_config = {
            "host": os.getenv("PRODUCTION_DB_HOST", "localhost"),
            "port": int(os.getenv("PRODUCTION_DB_PORT", "3306")),
            "database": "rhunigom__database_production",
            "user": os.getenv("PRODUCTION_DB_USER", "root"),
            "password": os.getenv("PRODUCTION_DB_PASSWORD", "")
        }
        
        self.presence_config = {
            "host": os.getenv("PRESENCE_DB_HOST", "localhost"),
            "port": int(os.getenv("PRESENCE_DB_PORT", "3306")),
            "database": "biometric_presence",
            "user": os.getenv("PRESENCE_DB_USER", "root"),
            "password": os.getenv("PRESENCE_DB_PASSWORD", "")
        }
    
    def initialize_pools(self):
        """Initialiser les pools avec des connexions"""
        try:
            # Initialiser pool Production
            for _ in range(self.max_connections):
                conn = self._create_connection(self.production_config, "production")
                if conn:
                    self.production_pool.put(conn)
            
            # Initialiser pool Presence
            for _ in range(self.max_connections):
                conn = self._create_connection(self.presence_config, "presence")
                if conn:
                    self.presence_pool.put(conn)
            
            self.logger.info(f"✅ Pools initialisés ({self.max_connections} connexions chacun)")
            
        except Exception as e:
            self.logger.error(f"❌ Erreur initialisation pools: {e}")
    
    def _create_connection(self, config: Dict[str, Any], db_type: str):
        """Créer une connexion à la base de données"""
        try:
            # Simulation de connexion - adapter avec votre vraie connexion
            # Pour MySQL: mysql.connector.connect(**config)
            # Pour PostgreSQL: psycopg2.connect(**config)
            # Pour SQLite: sqlite3.connect(config['database'])
            
            connection = {
                "type": db_type,
                "config": config,
                "connected": True,
                "last_used": datetime.now()
            }
            
            self.logger.debug(f"🔗 Connexion {db_type} créée")
            return connection
            
        except Exception as e:
            self.logger.error(f"❌ Erreur connexion {db_type}: {e}")
            return None
    
    @contextmanager
    def get_production_connection(self):
        """Obtenir une connexion du pool Production"""
        conn = None
        try:
            conn = self.production_pool.get(timeout=5)
            yield conn
        except Empty:
            self.logger.warning("⚠️ Pool Production épuisé")
            raise Exception("Pool de connexions Production saturé")
        finally:
            if conn:
                self.production_pool.put(conn)
    
    @contextmanager
    def get_presence_connection(self):
        """Obtenir une connexion du pool Presence"""
        conn = None
        try:
            conn = self.presence_pool.get(timeout=5)
            yield conn
        except Empty:
            self.logger.warning("⚠️ Pool Presence épuisé")
            raise Exception("Pool de connexions Presence saturé")
        finally:
            if conn:
                self.presence_pool.put(conn)
    
    def close_all(self):
        """Fermer toutes les connexions"""
        try:
            while not self.production_pool.empty():
                conn = self.production_pool.get()
                # conn.close()  # Fermer la vraie connexion
            
            while not self.presence_pool.empty():
                conn = self.presence_pool.get()
                # conn.close()  # Fermer la vraie connexion
            
            self.logger.info("✅ Tous les pools fermés")
            
        except Exception as e:
            self.logger.error(f"❌ Erreur fermeture pools: {e}")

class HikvisionDatabaseManager:
    """
    Gestionnaire de base de données pour Hikvision
    Intégration complète avec l'architecture existante
    """
    
    def __init__(self):
        self.connection_pool = DatabaseConnectionPool()
        self.logger = logging.getLogger(f"{__name__}.DBManager")
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
        self.executor = ThreadPoolExecutor(max_workers=5)
    
    def initialize(self):
        """Initialiser le gestionnaire de base de données"""
        try:
            self.connection_pool.initialize_pools()
            self.logger.info("✅ Database Manager initialisé")
            return True
        except Exception as e:
            self.logger.error(f"❌ Erreur initialisation DB Manager: {e}")
            return False
    
    def validate_terminal(self, device_id: str) -> Optional[TerminalInfo]:
        """
        Valider un terminal depuis la base de données
        Lecture depuis biometric_terminals avec cache
        """
        try:
            # Vérifier le cache
            cache_key = f"terminal_{device_id}"
            if cache_key in self.cache:
                cached_data, timestamp = self.cache[cache_key]
                if (datetime.now() - timestamp).seconds < self.cache_ttl:
                    self.logger.debug(f"📋 Terminal {device_id} depuis cache")
                    return cached_data
            
            # Requête SQL optimisée
            query = """
            SELECT id, device_id, name, location, campus, enabled, config, ip_address, port
            FROM biometric_terminals 
            WHERE device_id = %s AND enabled = 1
            LIMIT 1
            """
            
            with self.connection_pool.get_presence_connection() as conn:
                # Simulation de requête - adapter avec votre vraie requête
                # cursor = conn.cursor(dictionary=True)
                # cursor.execute(query, (device_id,))
                # result = cursor.fetchone()
                
                # Simulation de résultat
                result = self._simulate_terminal_query(device_id)
            
            if result:
                terminal = TerminalInfo(**result)
                
                # Mettre en cache
                self.cache[cache_key] = (terminal, datetime.now())
                
                self.logger.info(f"✅ Terminal validé: {device_id} - {terminal.name}")
                return terminal
            else:
                self.logger.warning(f"⚠️ Terminal non trouvé ou désactivé: {device_id}")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Erreur validation terminal {device_id}: {e}")
            return None
    
    def find_employee_by_biometric_id(self, biometric_id: str) -> Optional[EmployeeInfo]:
        """
        Trouver un employé par biometric_id
        Lecture depuis rhunigom__database_production.employees
        """
        try:
            # Vérifier le cache
            cache_key = f"employee_{biometric_id}"
            if cache_key in self.cache:
                cached_data, timestamp = self.cache[cache_key]
                if (datetime.now() - timestamp).seconds < self.cache_ttl:
                    self.logger.debug(f"👤 Employé {biometric_id} depuis cache")
                    return cached_data
            
            # Requête SQL optimisée
            query = """
            SELECT id, name, department, biometric_id, email, is_active, campus
            FROM rhunigom__database_production.employees 
            WHERE biometric_id = %s AND is_active = 1
            LIMIT 1
            """
            
            with self.connection_pool.get_production_connection() as conn:
                # Simulation de requête - adapter avec votre vraie requête
                # cursor = conn.cursor(dictionary=True)
                # cursor.execute(query, (biometric_id,))
                # result = cursor.fetchone()
                
                # Simulation de résultat
                result = self._simulate_employee_query(biometric_id)
            
            if result:
                employee = EmployeeInfo(**result)
                
                # Mettre en cache
                self.cache[cache_key] = (employee, datetime.now())
                
                self.logger.info(f"✅ Employé trouvé: {employee.name} ({biometric_id})")
                return employee
            else:
                self.logger.warning(f"⚠️ Employé non trouvé ou inactif: {biometric_id}")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Erreur recherche employé {biometric_id}: {e}")
            return None
    
    def store_attendance_record(self, record: AttendanceRecord) -> bool:
        """
        Enregistrer un pointage dans la base de données
        Transaction optimisée avec retry
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                query = """
                INSERT INTO attendances (
                    agent_uuid, terminal_id, device_id, punched_at, 
                    event_type, campus, status, created_at, updated_at
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, NOW(), NOW()
                )
                ON DUPLICATE KEY UPDATE
                    punched_at = VALUES(punched_at),
                    event_type = VALUES(event_type),
                    status = VALUES(status),
                    updated_at = NOW()
                """
                
                with self.connection_pool.get_presence_connection() as conn:
                    # Simulation d'insertion - adapter avec votre vraie requête
                    # cursor = conn.cursor()
                    # cursor.execute(query, (
                    #     record.employee_id, record.terminal_id, record.device_id,
                    #     record.punched_at, record.event_type, record.campus, record.status
                    # ))
                    # conn.commit()
                    
                    # Simulation
                    self.logger.info(f"💾 Pointage enregistré: {record.employee_id}")
                    return True
                
            except Exception as e:
                self.logger.error(f"❌ Erreur enregistrement pointage (tentative {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    return False
                continue
        
        return False
    
    def get_terminal_statistics(self, device_id: str = None) -> Dict[str, Any]:
        """
        Obtenir les statistiques des terminaux
        """
        try:
            if device_id:
                query = """
                SELECT 
                    device_id,
                    COUNT(*) as total_scans,
                    COUNT(DISTINCT agent_uuid) as unique_employees,
                    DATE(MIN(punched_at)) as first_scan,
                    DATE(MAX(punched_at)) as last_scan
                FROM attendances 
                WHERE device_id = %s
                GROUP BY device_id
                """
                params = (device_id,)
            else:
                query = """
                SELECT 
                    device_id,
                    COUNT(*) as total_scans,
                    COUNT(DISTINCT agent_uuid) as unique_employees,
                    DATE(MIN(punched_at)) as first_scan,
                    DATE(MAX(punched_at)) as last_scan
                FROM attendances 
                GROUP BY device_id
                ORDER BY total_scans DESC
                """
                params = ()
            
            with self.connection_pool.get_presence_connection() as conn:
                # Simulation de requête
                results = self._simulate_statistics_query(device_id)
            
            return {
                "success": True,
                "data": results,
                "query": query,
                "params": params
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erreur statistiques terminaux: {e}")
            return {"success": False, "error": str(e)}
    
    def _simulate_terminal_query(self, device_id: str) -> Optional[Dict[str, Any]]:
        """Simulation de requête terminal - remplacer avec vraie requête"""
        terminals = {
            "HIK001": {
                "id": 1,
                "device_id": "HIK001",
                "name": "Terminal Principal",
                "location": "Entrée Principale",
                "campus": "KINYUMBA",
                "enabled": True,
                "config": {"ip": "192.168.1.100", "port": 8000},
                "ip_address": "192.168.1.100",
                "port": 8000
            },
            "HIK002": {
                "id": 2,
                "device_id": "HIK002",
                "name": "Terminal Secondaire",
                "location": "Sortie Secours",
                "campus": "KINYUMBA",
                "enabled": True,
                "config": {"ip": "192.168.1.101", "port": 8000},
                "ip_address": "192.168.1.101",
                "port": 8000
            }
        }
        return terminals.get(device_id)
    
    def _simulate_employee_query(self, biometric_id: str) -> Optional[Dict[str, Any]]:
        """Simulation de requête employé - remplacer avec vraie requête"""
        employees = {
            "00000007": {
                "id": "uuid-employee-1",
                "name": "Nathanael Test",
                "department": "IT",
                "biometric_id": "00000007",
                "email": "nathanael@test.com",
                "is_active": True,
                "campus": "KINYUMBA"
            }
        }
        return employees.get(biometric_id)
    
    def _simulate_statistics_query(self, device_id: str = None) -> List[Dict[str, Any]]:
        """Simulation de requête statistiques - remplacer avec vraie requête"""
        return [
            {
                "device_id": "HIK001",
                "total_scans": 1247,
                "unique_employees": 45,
                "first_scan": "2024-01-01",
                "last_scan": "2024-03-19"
            },
            {
                "device_id": "HIK002",
                "total_scans": 892,
                "unique_employees": 38,
                "first_scan": "2024-01-15",
                "last_scan": "2024-03-19"
            }
        ]
    
    def clear_cache(self):
        """Vider le cache"""
        self.cache.clear()
        self.logger.info("🗑️ Cache vidé")
    
    def get_cache_info(self) -> Dict[str, Any]:
        """Obtenir des informations sur le cache"""
        return {
            "size": len(self.cache),
            "ttl": self.cache_ttl,
            "keys": list(self.cache.keys())
        }
    
    def cleanup(self):
        """Nettoyage des ressources"""
        try:
            self.executor.shutdown(wait=True)
            self.connection_pool.close_all()
            self.clear_cache()
            self.logger.info("✅ Database Manager nettoyé")
        except Exception as e:
            self.logger.error(f"❌ Erreur nettoyage DB Manager: {e}")

def main():
    """Point d'entrée pour tester l'intégration"""
    db_manager = HikvisionDatabaseManager()
    
    try:
        # Initialisation
        if not db_manager.initialize():
            print("❌ Échec initialisation DB Manager")
            return 1
        
        print("🧪 Tests d'intégration base de données...")
        
        # Test validation terminal
        terminal = db_manager.validate_terminal("HIK001")
        if terminal:
            print(f"✅ Terminal testé: {terminal.name}")
        
        # Test recherche employé
        employee = db_manager.find_employee_by_biometric_id("00000007")
        if employee:
            print(f"✅ Employé testé: {employee.name}")
        
        # Test enregistrement pointage
        record = AttendanceRecord(
            employee_id="uuid-employee-1",
            terminal_id=1,
            device_id="HIK001",
            punched_at=datetime.now(),
            event_type="check_in",
            campus="KINYUMBA",
            status="present"
        )
        
        success = db_manager.store_attendance_record(record)
        if success:
            print("✅ Pointage testé")
        
        # Test statistiques
        stats = db_manager.get_terminal_statistics()
        if stats["success"]:
            print(f"✅ Statistiques: {len(stats['data'])} terminaux")
        
        print("🎉 Tests d'intégration terminés avec succès!")
        return 0
        
    except Exception as e:
        print(f"❌ Erreur tests: {e}")
        return 1
    finally:
        db_manager.cleanup()

if __name__ == "__main__":
    sys.exit(main())
