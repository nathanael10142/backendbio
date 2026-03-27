import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.production import User, AuditLog
from app.models.settings import SystemSetting, BiometricTerminal, SettingsAuditLog, TerminalAuditLog
from app.services.config_manager import get_config_manager

logger = logging.getLogger(__name__)

class SettingsService:
        """
    Service de paramètres - Passerelle pour les écritures complexes
    Utilise ConfigManager pour toutes les lectures (cache optimisé)
        """
    
    def __init__(self, db: Session = None):
        self.db = db
        self.config_manager = get_config_manager(db) if db else None

    def get_all_settings(self, db: Session) -> Dict[str, Any]:
        """
        Récupère tous les paramètres via ConfigManager (cache optimisé)
        """
        try:
            if not self.config_manager:
                self.config_manager = get_config_manager(db)
            
            # Utiliser ConfigManager directement (déjà avec cache)
            config = self.config_manager.get_complete_config()
            
            # Mapper vers la structure attendue par le frontend
            return self._map_config_to_frontend_structure(config)
            
        except Exception as e:
            logger.error(f"Erreur lecture paramètres via ConfigManager: {e}")
    
    def _map_config_to_frontend_structure(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Mappe la structure ConfigManager vers le format frontend"""
        
        # Mapper les catégories
        if config.get('attendance'):
            attendance = config['attendance']
            frontend_settings["workHours"]["entryStartTime"] = attendance.get('work_start_time', '06:00')
            frontend_settings["workHours"]["entryEndTime"] = attendance.get('entry_deadline', '08:00')
            frontend_settings["workHours"]["absenceThreshold"] = attendance.get('grace_limit', '08:20')
            frontend_settings["workHours"]["exitStartTime"] = attendance.get('work_end_time', '16:00')
            frontend_settings["workHours"]["timezone"] = config.get('system', {}).get('timezone', 'Africa/Lubumbashi')
        
        if config.get('hikvision'):
            hikvision = config['hikvision']
            frontend_settings["biometric"]["terminalIp"] = hikvision.get('ip')
            frontend_settings["biometric"]["terminalTimeout"] = hikvision.get('timeout', 30)
        
        # Ajouter les terminaux
        if self.config_manager:
            terminals = self.config_manager.get_enabled_terminals()
            frontend_settings["biometric"]["terminals"] = [terminal.to_dict() for terminal in terminals]
        
        return frontend_settings

    async def get_category_settings(self, db: Session, category: str) -> Optional[Dict[str, Any]]:
        try:
            all_settings = await self.get_all_settings(db)
            return all_settings.get(category)
        except Exception as e:
            logger.error(f"Erreur récupération catégorie {category}: {e}")
            return None

    async def save_all_settings(self, db: Session, settings_data: Dict[str, Any], user_id: str) -> bool:
        try:
            validation_result = await self.validate_settings(settings_data)
            if not validation_result["valid"]:
                logger.error(f"Validation échouée: {validation_result['errors']}")
                return False
            
            from app.models.settings import SystemSetting
            
            for category, category_data in settings_data.items():
                    for key, value in category_data.items():
                        setting = db.query(SystemSetting).filter_by(category=category, key_name=key).first()
                        
                        if setting:
                            old_value = setting.get_typed_value()
                            setting.set_typed_value(value)
                            setting.updated_by = user_id
                            
                            await self._log_setting_change_detail(db, setting.id, user_id, 'update', old_value, value)
                        else:
                            new_setting = SystemSetting(
                                category=category,
                                key_name=key,
                                data_type=self._detect_type(value),
                                updated_by=user_id
                            )
                            new_setting.set_typed_value(value)
                            db.add(new_setting)
                            
                            await self._log_setting_change_detail(db, None, user_id, 'create', None, value, category, key)
            
            if 'biometric' in settings_data and 'terminals' in settings_data['biometric']:
                await self._save_terminals(db, settings_data['biometric']['terminals'], user_id)
            
            await self._log_settings_change(db, user_id, "save_all", settings_data)
            
            db.commit()
            
            # Plus de cache local - ConfigManager gère son propre cache
            # Forcer le rafraîchissement du cache ConfigManager
            if self.config_manager:
                self.config_manager.clear_cache()
            
            logger.info("Paramètres sauvegardés avec succès en BDD")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"❌ Erreur sauvegarde BDD: {e}")
            return False

    async def _save_terminals(self, db: Session, terminals_data: List[Dict[str, Any]], user_id: str):
        try:
            from app.models.settings import BiometricTerminal, TerminalAuditLog
            
            existing_terminals = {t.id: t for t in db.query(BiometricTerminal).all()}
            
            for terminal_data in terminals_data:
                terminal_id = terminal_data.get('id')
                
                if terminal_id in existing_terminals:
                    terminal = existing_terminals[terminal_id]
                    old_data = terminal.to_dict()
                    
                    for key, value in terminal_data.items():
                        if key != 'id' and hasattr(terminal, key):
                            setattr(terminal, key, value)
                    
                    terminal.updated_by = user_id
                    
                    audit_log = TerminalAuditLog(
                        terminal_id=terminal_id,
                        user_id=user_id,
                        action='update',
                        details={'old_data': old_data, 'new_data': terminal_data},
                        timestamp=datetime.now()
                    )
                    db.add(audit_log)
                else:
                    new_terminal = BiometricTerminal(
                        id=terminal_id,
                        name=terminal_data.get('name'),
                        location=terminal_data.get('location'),
                        ip=terminal_data.get('ip'),
                        port=terminal_data.get('port', 80),
                        ehome_port=terminal_data.get('ehomePort', 7660),
                        ehome_server_ip=terminal_data.get('ehomeServerIp'),
                        ehome_device_account=terminal_data.get('ehomeDeviceAccount'),
                        ehome_key=terminal_data.get('ehomeKey'),
                        enabled=terminal_data.get('enabled', True),
                        updated_by=user_id
                    )
                    db.add(new_terminal)
                    
                    audit_log = TerminalAuditLog(
                        terminal_id=terminal_id,
                        user_id=user_id,
                        action='create',
                        details={'data': terminal_data},
                        timestamp=datetime.now()
                    )
                    db.add(audit_log)
            
            current_terminal_ids = {t.get('id') for t in terminals_data}
            for terminal_id, terminal in existing_terminals.items():
                if terminal_id not in current_terminal_ids:
                    terminal.enabled = False
                    terminal.updated_by = user_id
                    
                    audit_log = TerminalAuditLog(
                        terminal_id=terminal_id,
                        user_id=user_id,
                        action='delete',
                        details={'disabled': True},
                        timestamp=datetime.now()
                    )
                    db.add(audit_log)
            
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde terminaux: {e}")
            raise

    async def update_category_settings(self, db: Session, category: str, category_data: Dict[str, Any], user_id: str) -> bool:
        try:
            from app.models.settings import SystemSetting
            
            # Validation (ton code existant est parfait ici)
            category_validation = await self.validate_category(category, category_data)
            if not category_validation["valid"]:
                logger.error(f"❌ Validation catégorie {category} échouée: {category_validation['errors']}")
                return False
            
            # Persistance en BDD
            for key, value in category_data.items():
                setting = db.query(SystemSetting).filter_by(category=category, key_name=key).first()
                
                if setting:
                    # Logger l'ancienne valeur pour l'audit
                    old_value = setting.get_typed_value()
                    setting.set_typed_value(value)
                    setting.updated_by = user_id
                    
                    # Créer un log d'audit pour ce changement
                    await self._log_setting_change_detail(db, setting.id, user_id, 'update', old_value, value)
                else:
                    # Si le paramètre n'existe pas encore en BDD, on le crée
                    new_setting = SystemSetting(
                        category=category,
                        key_name=key,
                        data_type=self._detect_type(value),
                        updated_by=user_id
                    )
                    new_setting.set_typed_value(value)
                    db.add(new_setting)
                    
                    # Logger la création
                    await self._log_setting_change_detail(db, None, user_id, 'create', None, value, category, key)

            # Audit Log (utilise ta méthode existante)
            await self._log_settings_change(db, user_id, f"update_{category}", category_data)
            
            db.commit()
            
            # Plus de cache local - ConfigManager gère son propre cache
            # Forcer le rafraîchissement du cache ConfigManager
            if self.config_manager:
                self.config_manager.clear_cache()
            
            logger.info(f"✅ Catégorie {category} mise à jour avec succès en BDD")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"❌ Erreur commit BDD: {e}")
            return False

    async def validate_settings(self, settings_data: Dict[str, Any]) -> Dict[str, Any]:
        """Valider tous les paramètres système"""
        try:
            validation_result = {
                "valid": True,
                "overallScore": 100,
                "categories": {},
                "errors": [],
                "warnings": [],
                "recommendations": []
            }
            
            # Valider chaque catégorie
            for category, data in settings_data.items():
                    category_validation = await self.validate_category(category, data)
                    validation_result["categories"][category] = category_validation
                    
                    if not category_validation["valid"]:
                        validation_result["valid"] = False
                        validation_result["errors"].extend(category_validation["errors"])
                    
                    validation_result["warnings"].extend(category_validation["warnings"])
                    validation_result["recommendations"].extend(category_validation["recommendations"])
            
            # Calculer le score global
            if validation_result["categories"]:
                scores = [cat.get("score", 100) for cat in validation_result["categories"].values()]
                validation_result["overallScore"] = sum(scores) // len(scores)
            
            return validation_result
            
        except Exception as e:
            logger.error(f"❌ Erreur validation paramètres: {e}")
            return {
                "valid": False,
                "overallScore": 0,
                "categories": {},
                "errors": [f"Erreur de validation: {str(e)}"],
                "warnings": [],
                "recommendations": []
            }

    async def validate_category(self, category: str, category_data: Dict[str, Any]) -> Dict[str, Any]:
        """Valider une catégorie spécifique de paramètres"""
        try:
            validation = {
                "valid": True,
                "score": 100,
                "errors": [],
                "warnings": [],
                "recommendations": []
            }
            
            if category == "workHours":
                validation = self._validate_work_hours(category_data)
            elif category == "attendance":
                validation = self._validate_attendance(category_data)
            elif category == "biometric":
                validation = self._validate_biometric(category_data)
            elif category == "notifications":
                validation = self._validate_notifications(category_data)
            elif category == "admin":
                validation = self._validate_admin(category_data)
            elif category == "system":
                validation = self._validate_system(category_data)
            elif category == "reports":
                validation = self._validate_reports(category_data)
            elif category == "security":
                validation = self._validate_security(category_data)
            
            return validation
            
        except Exception as e:
            logger.error(f"❌ Erreur validation catégorie {category}: {e}")
            return {
                "valid": False,
                "score": 0,
                "errors": [f"Erreur validation {category}: {str(e)}"],
                "warnings": [],
                "recommendations": []
            }

    def _validate_work_hours(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des horaires de travail"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation des heures
        time_fields = ["entryStartTime", "entryEndTime", "lateThreshold", "absenceThreshold", "workStartTime", "workEndTime", "exitStartTime", "exitEndTime"]
        for field in time_fields:
            if field in data and not self._is_valid_time(data[field]):
                validation["valid"] = False
                validation["errors"].append(f"Format d'heure invalide pour {field}")
                validation["score"] -= 10
        
        # Validation logique des heures
        if "entryStartTime" in data and "entryEndTime" in data:
            if data["entryStartTime"] >= data["entryEndTime"]:
                validation["valid"] = False
                validation["errors"].append("L'heure de début doit être avant l'heure de fin")
                validation["score"] -= 15
        
        # Validation des jours de travail
        if "workDays" in data and not isinstance(data["workDays"], list):
            validation["valid"] = False
            validation["errors"].append("Les jours de travail doivent être une liste")
            validation["score"] -= 10
        
        return validation

    def _validate_biometric(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres biométriques"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation des terminaux
        if "terminals" in data:
            if not isinstance(data["terminals"], list):
                validation["valid"] = False
                validation["errors"].append("Les terminaux doivent être une liste")
                validation["score"] -= 10
            else:
                for i, terminal in enumerate(data["terminals"]):
                    if not terminal.get("ip"):
                        validation["valid"] = False
                        validation["errors"].append(f"Terminal {i+1}: IP manquante")
                        validation["score"] -= 5
                    
                    if not terminal.get("port") or not (1 <= terminal["port"] <= 65535):
                        validation["valid"] = False
                        validation["errors"].append(f"Terminal {i+1}: Port invalide")
                        validation["score"] -= 5
        
        # Validation EHome
        ehome_fields = ["ehomePort", "ehomeServerIp", "ehomeDeviceAccount", "ehomeKey"]
        for field in ehome_fields:
            if field in data and not data[field]:
                validation["warnings"].append(f"Configuration EHome {field} vide")
                validation["score"] -= 5
        
        return validation

    def _validate_attendance(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de présence"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation des seuils
        if "lateThreshold" in data and not isinstance(data["lateThreshold"], (int, float)):
            validation["valid"] = False
            validation["errors"].append("Le seuil de retard doit être numérique")
            validation["score"] -= 10
        
        if "absenceThreshold" in data and not isinstance(data["absenceThreshold"], (int, float)):
            validation["valid"] = False
            validation["errors"].append("Le seuil d'absence doit être numérique")
            validation["score"] -= 10
        
        return validation

    def _validate_notifications(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de notification"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation des types de notification
        bool_fields = ["emailEnabled", "smsEnabled", "pushEnabled"]
        for field in bool_fields:
            if field in data and not isinstance(data[field], bool):
                validation["valid"] = False
                validation["errors"].append(f"Le champ {field} doit être booléen")
                validation["score"] -= 5
        
        return validation

    def _validate_admin(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres d'administration"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation des limites numériques
        if "maxUsers" in data and not isinstance(data["maxUsers"], int):
            validation["valid"] = False
            validation["errors"].append("Le nombre maximum d'utilisateurs doit être entier")
            validation["score"] -= 10
        
        if "sessionTimeout" in data and not isinstance(data["sessionTimeout"], int):
            validation["valid"] = False
            validation["errors"].append("Le timeout de session doit être entier")
            validation["score"] -= 10
        
        return validation

    def _validate_system(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres système"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation du fuseau horaire
        if "timezone" in data and not data["timezone"]:
            validation["warnings"].append("Fuseau horaire non spécifié")
            validation["score"] -= 5
        
        return validation

    def _validate_reports(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de rapports"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation des formats de rapport
        if "reportFormats" in data:
            valid_formats = ["PDF", "Excel", "CSV"]
            for fmt in data["reportFormats"]:
                if fmt not in valid_formats:
                    validation["warnings"].append(f"Format de rapport non valide: {fmt}")
                    validation["score"] -= 5
        
        return validation

    def _validate_security(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de sécurité"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation des limites de sécurité
        if "failedAttemptsLimit" in data and not isinstance(data["failedAttemptsLimit"], int):
            validation["valid"] = False
            validation["errors"].append("La limite de tentatives échouées doit être entière")
            validation["score"] -= 10
        
        return validation

    async def reset_category_settings(self, db: Session, category: str, user_id: str) -> bool:
        """Réinitialiser une catégorie aux valeurs par défaut"""
        # PLUS DE FALLBACK - La BDD doit contenir toutes les valeurs
        raise ValueError(f"❌ Réinitialisation non supportée - La catégorie {category} doit être configurée manuellement dans la base de données")

    def _validate_admin(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres d'administration"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        # Validation des limites numériques
        if "maxUsers" in data and not isinstance(data["maxUsers"], int):
            validation["valid"] = False
            validation["errors"].append("Le nombre maximum d'utilisateurs doit être entier")
            validation["score"] -= 10
        
        if "sessionTimeout" in data and not isinstance(data["sessionTimeout"], int):
        validation["valid"] = False
        validation["errors"].append("Le timeout de session doit être entier")
        validation["score"] -= 10
    
        return validation

    def _validate_system(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres système"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
    
        # Validation du fuseau horaire
        if "timezone" in data and not data["timezone"]:
        validation["warnings"].append("Fuseau horaire non spécifié")
        validation["score"] -= 5
    
        return validation

    def _validate_reports(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de rapports"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
    
        # Validation des formats de rapport
        if "reportFormats" in data:
        valid_formats = ["PDF", "Excel", "CSV"]
        for fmt in data["reportFormats"]:
            if fmt not in valid_formats:
                validation["warnings"].append(f"Format de rapport non valide: {fmt}")
                validation["score"] -= 5
    
        return validation

    def _validate_security(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de sécurité"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
    
        # Validation des limites de sécurité
        if "failedAttemptsLimit" in data and not isinstance(data["failedAttemptsLimit"], int):
        validation["valid"] = False
        validation["errors"].append("La limite de tentatives échouées doit être entière")
        validation["score"] -= 10
    
        return validation

async def reset_category_settings(self, db: Session, category: str, user_id: str) -> bool:
        """Réinitialiser une catégorie aux valeurs par défaut"""
    try:
        if category not in self.default_settings:
            logger.error(f"❌ Catégorie invalide: {category}")
            return False
        
        success = await self.update_category_settings(db, category, default_category, user_id)
        
        if success:
            logger.info(f"✅ Catégorie {category} réinitialisée avec succès")
        
        return success
        
    except Exception as e:
        logger.error(f"❌ Erreur réinitialisation catégorie {category}: {e}")
        return False

async def test_ehome_connectivity(self, terminal_data: Dict[str, Any], max_retries: int = 3) -> Dict[str, Any]:
    try:
        import asyncio
        from datetime import datetime
        
        ip = terminal_data.get('ehomeServerIp', terminal_data.get('ip'))
        port = terminal_data.get('ehomePort', 7660)
        
        if not ip or not port:
            return {
                "success": False,
                "error": "IP ou port manquant",
                "reachable": False,
                "response_time": None,
                "timestamp": datetime.now().isoformat()
            }
        
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                start_time = asyncio.get_event_loop().time()
                
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=5.0
                )
                
                end_time = asyncio.get_event_loop().time()
                response_time = round((end_time - start_time) * 1000, 2)
                
                writer.close()
                await writer.wait_closed()
                
                logger.info(f"✅ Test EHome réussi: {ip}:{port} ({response_time}ms) - tentative {attempt + 1}")
                
                return {
                    "success": True,
                    "reachable": True,
                    "response_time": response_time,
                    "ip": ip,
                    "port": port,
                    "timestamp": datetime.now().isoformat(),
                    "message": f"Connexion établie en {response_time}ms",
                    "attempts": attempt + 1
                }
                
            except (asyncio.TimeoutError, ConnectionRefusedError, OSError) as e:
                last_exception = e
                if attempt < max_retries - 1:
                    logger.warning(f"⚠️ Tentative {attempt + 1} échouée: {ip}:{port} - {str(e)}")
                    await asyncio.sleep(1.0)
                continue
        
        end_time = asyncio.get_event_loop().time()
        response_time = round((end_time - start_time) * 1000, 2)
        
        logger.warning(f"❌ Test EHome échoué après {max_retries} tentatives: {ip}:{port} - {str(last_exception)}")
        
        return {
            "success": False,
            "reachable": False,
            "response_time": response_time,
            "ip": ip,
            "port": port,
            "error": str(last_exception),
            "timestamp": datetime.now().isoformat(),
            "message": f"Échec après {max_retries} tentatives",
            "attempts": max_retries
        }
                "reachable": False,
                "response_time": None,
                "timestamp": datetime.now().isoformat()
            }

    def _detect_type(self, value: Any) -> str:
        """Détecter le type de données pour le stockage en BDD"""
        if isinstance(value, bool):
            return 'boolean'
        elif isinstance(value, int):
            return 'integer'
        elif isinstance(value, float):
            return 'float'
        elif isinstance(value, dict):
            return 'json'
        elif isinstance(value, list):
            return 'array'
        else:
            return 'string'

    async def _log_setting_change_detail(self, db: Session, setting_id: Optional[int], user_id: str, action: str, 
                                      old_value: Any, new_value: Any, category: Optional[str] = None, 
                                      key_name: Optional[str] = None):
        """Logger un changement détaillé de paramètre SANS commit"""
        try:
            from app.models.settings import SettingsAuditLog
            
            audit_log = SettingsAuditLog(
                setting_id=setting_id,
                user_id=user_id,
                action=action,
                old_value=str(old_value) if old_value is not None else None,
                new_value=str(new_value) if new_value is not None else None,
                timestamp=datetime.now()
            )
            
            db.add(audit_log)
            # PAS DE COMMIT ICI - géré par la méthode appelante
            
        except Exception as e:
            logger.error(f"❌ Erreur logging détail changement: {e}")

    def _is_valid_time(self, time_str: str) -> bool:
        """Vérifier si une chaîne est un format d'heure valide (HH:MM)"""
        try:
            if not time_str or len(time_str) != 5 or ':' not in time_str:
                return False
            
            hours, minutes = time_str.split(':')
            hours = int(hours)
            minutes = int(minutes)
            
            return 0 <= hours <= 23 and 0 <= minutes <= 59
            
        except (ValueError, AttributeError):
            return False
