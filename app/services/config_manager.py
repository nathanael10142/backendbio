"""
UNIGOM Biométrie - Gestionnaire de Configuration Database-First
Centralise toute la configuration depuis la base de données avec fallback .env
"""

from sqlalchemy.orm import Session
from app.models.settings import SystemSetting, BiometricTerminal
from typing import Any, Optional, Dict, List
import os
import logging
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class ConfigManager:
    def __init__(self, db: Optional[Session] = None):
        self.db = db
        self._cache = {}
        self._cache_timestamp = {}
        self._cache_ttl = 300 

    def init_db(self, db: Session):
        self.db = db

    def get_category_settings(self, category: str) -> Dict[str, Any]:
        """Récupère tous les paramètres d'une catégorie spécifique"""
        if not self.db:
            return {}
            
        cache_key = f"category_{category}"
        if cache_key in self._cache:
            age = (datetime.now() - self._cache_timestamp[cache_key]).total_seconds()
            if age < self._cache_ttl:
                return self._cache[cache_key]
        
        try:
            from app.models.settings import SystemSetting
            settings = self.db.query(SystemSetting).filter(SystemSetting.category == category).all()
            
            category_settings = {}
            for setting in settings:
                category_settings[setting.key_name] = setting.get_typed_value()
            
            self._cache[cache_key] = category_settings
            self._cache_timestamp[cache_key] = datetime.now()
            
            return category_settings
        except Exception as e:
            logger.error(f"Erreur récupération catégorie {category}: {e}")
            return {}
    
    def clear_cache(self):
        """Vide le cache des paramètres"""
        self._cache.clear()
        self._cache_timestamp.clear()
        logger.info("Cache des paramètres vidé")
    
    def update_setting(self, category: str, key: str, value: Any):
        """Met à jour un paramètre spécifique"""
        if not self.db:
            return False
            
        try:
            from app.models.settings import SystemSetting
            setting = self.db.query(SystemSetting).filter(
                SystemSetting.category == category,
                SystemSetting.key_name == key
            ).first()
            
            if setting:
                setting.value = json.dumps(value) if isinstance(value, dict) else str(value)
                setting.updated_at = datetime.now()
                self.db.commit()
                
                # Invalider le cache
                cache_key = f"{category}.{key}"
                if cache_key in self._cache:
                    del self._cache[cache_key]
                    del self._cache_timestamp[cache_key]
                
                logger.info(f"Paramètre {category}.{key} mis à jour")
                return True
            else:
                logger.warning(f"Paramètre {category}.{key} non trouvé")
                return False
                
        except Exception as e:
            logger.error(f"Erreur mise à jour paramètre {category}.{key}: {e}")
            return False
    
    def get_value(self, category: str, key: str, default: Any = None) -> Any:
        """Récupère une valeur de paramètre spécifique"""
        cache_key = f"{category}.{key}"
        if cache_key in self._cache:
            age = (datetime.now() - self._cache_timestamp[cache_key]).total_seconds()
            if age < self._cache_ttl:
                return self._cache[cache_key]

        if self.db:
            try:
                setting = self.db.query(SystemSetting).filter_by(category=category, key_name=key).first()
                if setting:
                    val = self._cast_value(setting.value, setting.data_type)
                    self._cache[cache_key] = val
                    self._cache_timestamp[cache_key] = datetime.now()
                    return val
            except Exception as e:
                logger.error(f"❌ Erreur BDD Config: {e}")
        
        # Fallback par défaut si non trouvé ou en cas d'erreur
        logger.warning(f"⚠️ Paramètre {category}.{key} non trouvé, utilisation valeur par défaut: {default}")
        return default

    def _cast_value(self, value: str, data_type: str) -> Any:
        if value is None: return None
        try:
            if data_type in ('int', 'integer'): return int(value)
            if data_type in ('bool', 'boolean'): return value.lower() in ('true', '1', 'yes', 'on')
            if data_type == 'json': return json.loads(value) if value else {}
            return value
        except: return value

    def get_complete_config(self) -> Dict[str, Any]:
        """Structure fixe pour l'API"""
        try:
            settings = self.db.query(SystemSetting).all() if self.db else []
            system_data = {}
            for s in settings:
                if s.category not in system_data: system_data[s.category] = {}
                system_data[s.category][s.key_name] = self._cast_value(s.value, s.data_type)

            terminals = self.db.query(BiometricTerminal).all() if self.db else []
            terminals_list = []
            for t in terminals:
                terminals_list.append({
                    "id": t.id,
                    "name": t.name,
                    "ip": getattr(t, 'ip_address', getattr(t, 'ip', '0.0.0.0')),
                    "port": getattr(t, 'port', 7660),
                    "enabled": t.enabled
                })

            return {"system": system_data, "terminals": terminals_list, "status": "success"}
        except Exception as e:
            logger.error(f"❌ Erreur ConfigManager: {e}")
            return {"system": {}, "terminals": [], "status": "error"}

# --- EXPORTS POUR LE RESTE DU SYSTÈME ---
# C'est cette variable 'config_manager' que 'absence_service_final' recherche
config_manager = ConfigManager()

def get_config_manager(db: Session) -> ConfigManager:
    config_manager.init_db(db)
    return config_manager

def init_config_manager(db: Session):
    config_manager.init_db(db)
    logger.info("🚀 ConfigManager UNIGOM initialisé")
    
    # Vérifier et créer les paramètres critiques manquants
    ensure_critical_settings(db)

def ensure_critical_settings(db: Session):
    """Crée automatiquement les paramètres critiques s'ils manquent"""
    from app.models.settings import SystemSetting
    from datetime import datetime
    
    critical_settings = [
        ('attendance', 'entry_start_time', '07:00', 'string', 'Début période pointage entrée'),
        ('attendance', 'exit_start_time', '15:00', 'string', 'Début période pointage sortie'),
        ('attendance', 'exit_end_time', '18:00', 'string', 'Fin période pointage sortie'),
    ]
    
    for category, key_name, value, data_type, description in critical_settings:
        existing = db.query(SystemSetting).filter(
            SystemSetting.category == category,
            SystemSetting.key_name == key_name
        ).first()
        
        if not existing:
            new_setting = SystemSetting(
                category=category,
                key_name=key_name,
                value=value,
                data_type=data_type,
                description=description,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.add(new_setting)
            logger.info(f"✅ Paramètre critique créé: {category}.{key_name} = {value}")
    
    try:
        db.commit()
        logger.info("🎯 Paramètres critiques vérifiés/créés avec succès")
    except Exception as e:
        logger.error(f"❌ Erreur création paramètres critiques: {e}")
        db.rollback()