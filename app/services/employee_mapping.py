from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.presence import Employee
from app.models.production import Agent
import logging
import time

logger = logging.getLogger(__name__)

class EmployeeMappingService:
    """
    Service for mapping between employees (presence DB) and agents (production DB)
    Maps biometric_id (matricule) to agent_uuid
    """
    
    def __init__(self):
        self._cache = {}  # Simple in-memory cache
        self._cache_ttl = 300  # 5 minutes cache
    
    def find_agent_by_biometric_id(self, biometric_id: str, presence_db: Session, production_db: Session) -> Optional[str]:
        """
        Trouve l'UUID de l'agent en utilisant plusieurs stratégies.
        Note: biometric_id correspond au champ 'matricule' en base de données.
        """
        if not biometric_id or biometric_id == "unknown":
            return None
        
        # Check cache first
        cache_key = f"biometric_{biometric_id}"
        if cache_key in self._cache:
            cached_result = self._cache[cache_key]
            if cached_result and cached_result.get('expires', 0) > time.time():
                return cached_result.get('agent_uuid')
        
        # Stratégie 1: Correspondance directe par Matricule (La plus fiable)
        agent_uuid = self._map_by_matricule(biometric_id, presence_db, production_db)
        if agent_uuid:
            self._cache_result(cache_key, agent_uuid)
            return agent_uuid
        
        # Stratégie 2: Mapping via email
        agent_uuid = self._map_by_email(biometric_id, presence_db, production_db)
        if agent_uuid:
            self._cache_result(cache_key, agent_uuid)
            return agent_uuid
        
        # Stratégie 3: Mapping via recherche par nom
        agent_uuid = self._map_by_name(biometric_id, presence_db, production_db)
        if agent_uuid:
            self._cache_result(cache_key, agent_uuid)
            return agent_uuid
        
        logger.warning(f"No agent found for biometric_id (matricule): {biometric_id}")
        return None
    
    def _map_by_matricule(self, biometric_id: str, presence_db: Session, production_db: Session) -> Optional[str]:
        """
        Mapping via matricule -> agent.matricule
        """
        try:
            # ✅ CORRECTION: Utilisation de 'matricule' au lieu de 'biometric_id'
            employee = presence_db.query(Employee).filter(
                Employee.matricule == biometric_id,
                Employee.is_active == 1
            ).first()
            
            if not employee:
                return None
            
            # Match dans la table agents (Production)
            agent = production_db.query(Agent).filter(
                Agent.matricule == biometric_id,
                Agent.statut == 'actif'
            ).first()
            
            if agent:
                logger.info(f"Mapped {biometric_id} -> {agent.id} via matricule")
                return agent.id
                
        except Exception as e:
            logger.error(f"Error in matricule mapping: {e}")
        
        return None
    
    def _map_by_email(self, biometric_id: str, presence_db: Session, production_db: Session) -> Optional[str]:
        """
        Mapping via employee.email -> agent.email
        """
        try:
            # ✅ CORRECTION: Utilisation de 'matricule'
            employee = presence_db.query(Employee).filter(
                Employee.matricule == biometric_id,
                Employee.is_active == 1
            ).first()
            
            if not employee or not employee.email:
                return None
            
            agent = production_db.query(Agent).filter(
                Agent.email == employee.email,
                Agent.statut == 'actif'
            ).first()
            
            if agent:
                logger.info(f"Mapped {biometric_id} -> {agent.id} via email")
                return agent.id
                
        except Exception as e:
            logger.error(f"Error in email mapping: {e}")
        
        return None

    def _map_by_name(self, biometric_id: str, presence_db: Session, production_db: Session) -> Optional[str]:
        """
        Mapping par nom (Si le matricule échoue)
        """
        try:
            # ✅ CORRECTION: Utilisation de 'matricule'
            employee = presence_db.query(Employee).filter(
                Employee.matricule == biometric_id,
                Employee.is_active == 1
            ).first()
            
            if not employee:
                return None
            
            # On utilise la propriété .nom (ou .name selon ton modèle)
            agent = production_db.query(Agent).filter(
                Agent.nom == employee.nom,
                Agent.prenom == employee.prenom,
                Agent.statut == 'actif'
            ).first()
            
            if agent:
                logger.info(f"Mapped {biometric_id} -> {agent.id} via name")
                return agent.id
                
        except Exception as e:
            logger.error(f"Error in name mapping: {e}")
        
        return None

    def _cache_result(self, cache_key: str, agent_uuid: str):
        self._cache[cache_key] = {
            'agent_uuid': agent_uuid,
            'expires': time.time() + self._cache_ttl
        }
    
    def clear_cache(self):
        self._cache.clear()

    def get_mapping_stats(self, presence_db: Session, production_db: Session) -> Dict[str, Any]:
        """Récupère les statistiques de mapping"""
        try:
            total_employees = presence_db.query(Employee).filter(
                Employee.matricule.isnot(None),
                Employee.is_active == 1
            ).count()
            
            total_agents = production_db.query(Agent).filter(
                Agent.statut == 'actif'
            ).count()
            
            return {
                'total_employees_with_biometric': total_employees,
                'total_active_agents': total_agents,
                'successful_mappings': len(self._cache),
                'success_rate': round((len(self._cache) / total_employees * 100), 2) if total_employees > 0 else 0,
                'cache_size': len(self._cache)
            }
        except Exception as e:
            logger.error(f"Error stats: {e}")
            return {'error': str(e)}

# Global mapping service instance
mapping_service = EmployeeMappingService()