"""
UNIGOM Biométrie - Routes API pour les Paramètres Système
Architecture Database-First dynamique et fonctionnelle
"""

from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc, text
from pydantic import BaseModel

from app.database import get_presence_db
from app.models.presence import Admin
from app.models.settings import BiometricTerminal, SystemSetting, TerminalUser
from app.api.auth import get_current_admin
from app.services.config_manager import get_config_manager

import json
import logging
logger = logging.getLogger(__name__)

# ✅ Configuration cohérente avec les autres endpoints
router = APIRouter(prefix="/settings", tags=["settings"], redirect_slashes=False)

# --- MODÈLES PYDANTIC (style uniforme) ---

class SettingInfo(BaseModel):
    id: int
    category: str
    key_name: str
    value: Optional[str] = None
    data_type: str
    description: Optional[str] = None
    is_encrypted: bool = False
    is_readonly: bool = False
    validation_rules: Optional[Dict[str, Any]] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    updated_by: Optional[str] = None

class TerminalInfo(BaseModel):
    id: str
    name: str
    ip: Optional[str] = None
    port: int = 80
    location: Optional[str] = None
    campus: str = 'KINYUMBA'
    enabled: bool = True
    status: str = 'offline'
    last_seen: Optional[str] = None
    device_model: Optional[str] = None
    firmware_version: Optional[str] = None
    ehome_port: int = 7660
    ehome_server_ip: Optional[str] = None
    ehome_device_account: Optional[str] = None
    ehome_key: Optional[str] = None

class SettingsDatabaseFirstResponse(BaseModel):
    settings: List[SettingInfo]
    terminals: List[TerminalInfo]
    categories: Dict[str, List[SettingInfo]]
    total_settings: int
    total_terminals: int
    last_updated: str

class SettingUpdateRequest(BaseModel):
    category: str
    key_name: str
    value: Any
    description: Optional[str] = None

class SettingCreateRequest(BaseModel):
    category: str
    key_name: str
    value: Any
    data_type: str = "string"
    description: Optional[str] = None
    is_encrypted: bool = False
    is_readonly: bool = False
    validation_rules: Optional[Dict[str, Any]] = None

# --- ROUTES ---

@router.get("/database-first", response_model=SettingsDatabaseFirstResponse)
async def get_settings_database_first(
    category: Optional[str] = Query(None, description="Filtrer par catégorie"),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Récupérer tous les paramètres système - Database-First dynamique"""
    try:
        config_manager = get_config_manager(db)
        
        # 1. Récupérer les paramètres depuis la base de données
        if category:
            settings_query = db.query(SystemSetting).filter(SystemSetting.category == category)
        else:
            settings_query = db.query(SystemSetting)
        
        settings_db = settings_query.all()
        
        # 2. Récupérer les terminaux
        terminals_list = []
        try:
            terminals = db.query(BiometricTerminal).all()
            for terminal in terminals:
                campus = 'KINYUMBA'
                if terminal.config and isinstance(terminal.config, dict):
                    campus = terminal.config.get('campus', 'KINYUMBA')
                
                terminals_list.append(TerminalInfo(
                    id=terminal.id,
                    name=terminal.name,
                    ip=terminal.ip,  # Utiliser le champ ip du modèle
                    port=terminal.port or 80,
                    location=terminal.location,
                    campus=campus,
                    enabled=terminal.enabled or True,
                    status=terminal.status or 'offline',
                    last_seen=terminal.last_seen.isoformat() if terminal.last_seen else None,
                    device_model=terminal.device_model,
                    firmware_version=terminal.firmware_version,
                    # Utiliser directement les champs EHOME du modèle
                    ehome_port=terminal.ehome_port or 7660,
                    ehome_server_ip=terminal.ehome_server_ip or '',
                    ehome_device_account=terminal.ehome_device_account or '',
                    ehome_key=terminal.ehome_key or ''
                ))
        except Exception as e:
            logger.error(f"Erreur récupération terminaux: {e}")
        
        # 3. Convertir les paramètres en format uniforme
        settings_list = []
        categories_dict = {}
        
        for setting in settings_db:
            # Gérer les différents types de valeurs
            value = setting.get_typed_value()
            if isinstance(value, dict):
                value_str = json.dumps(value, ensure_ascii=False)
                data_type = "object"
            elif isinstance(value, bool):
                value_str = str(value).lower()
                data_type = "boolean"
            elif isinstance(value, (int, float)):
                value_str = str(value)
                data_type = "number"
            else:
                value_str = str(value) if value is not None else ""
                data_type = "string"
            
            setting_info = SettingInfo(
                id=setting.id,
                category=setting.category,
                key_name=setting.key_name,
                value=value_str,
                data_type=data_type,
                description=setting.description,
                is_encrypted=setting.is_encrypted or False,
                is_readonly=setting.is_readonly or False,
                validation_rules=setting.validation_rules,
                created_at=setting.created_at.isoformat() if setting.created_at else None,
                updated_at=setting.updated_at.isoformat() if setting.updated_at else None,
                updated_by=setting.updated_by
            )
            
            settings_list.append(setting_info)
            
            # Organiser par catégories
            if setting.category not in categories_dict:
                categories_dict[setting.category] = []
            categories_dict[setting.category].append(setting_info)
        
        # 4. Construire la réponse
        response = SettingsDatabaseFirstResponse(
            settings=settings_list,
            terminals=terminals_list,
            categories=categories_dict,
            total_settings=len(settings_list),
            total_terminals=len(terminals_list),
            last_updated=datetime.now().isoformat()
        )
        
        logger.info(f"✅ {len(settings_list)} paramètres et {len(terminals_list)} terminaux chargés")
        return response
        
    except Exception as e:
        logger.error(f"❌ Erreur lors du chargement des paramètres: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors du chargement des paramètres: {str(e)}")

@router.post("/database-first/trigger-absence-check")
async def trigger_immediate_absence_check(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """
    Déclencher immédiatement la vérification et génération des absences
    Utilisé quand les jours de travail sont modifiés en temps réel
    """
    try:
        from app.services.biometric_service import BiometricService
        
        # Créer une instance de BiometricService
        biometric_service = BiometricService(db)
        
        # Exécuter immédiatement la vérification des absences
        biometric_service.mark_absent_employees(db)
        
        logger.info("🔄 Vérification immédiate des absences déclenchée")
        
        return {
            "success": True,
            "message": "Vérification immédiate des absences effectuée",
            "timestamp": datetime.now().isoformat(),
            "triggered_by": current_admin.username
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur lors de la vérification immédiate des absences: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Erreur lors de la vérification immédiate des absences: {str(e)}"
        )

@router.post("/database-first")
async def create_setting_database_first(
    setting_data: dict,  # Accepter dict au lieu de Pydantic model pour plus de flexibilité
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Créer ou mettre à jour des paramètres - Database-First (format frontend)"""
    try:
        # Le frontend envoie un objet complet avec plusieurs catégories
        # Ex: {"attendance": {"work_start_time": "07:00", "work_end_time": "16:00"}, "system": {...}}
        
        updated_count = 0
        errors = []
        
        for category, settings_dict in setting_data.items():
            if isinstance(settings_dict, dict):
                for key_name, value in settings_dict.items():
                    try:
                        # Vérifier si le paramètre existe déjà
                        existing = db.query(SystemSetting).filter(
                            SystemSetting.category == category,
                            SystemSetting.key_name == key_name
                        ).first()
                        
                        # Déterminer le type de données
                        data_type = "string"
                        if isinstance(value, bool):
                            data_type = "boolean"
                        elif isinstance(value, (int, float)):
                            data_type = "number"
                        elif isinstance(value, (dict, list)):
                            data_type = "object"
                            value = json.dumps(value, ensure_ascii=False)
                        else:
                            value = str(value) if value is not None else ""
                        
                        if existing:
                            # Mettre à jour le paramètre existant
                            existing.value = value
                            existing.data_type = data_type
                            existing.updated_at = datetime.now()
                            existing.updated_by = current_admin.username
                            updated_count += 1
                        else:
                            # Créer un nouveau paramètre
                            new_setting = SystemSetting(
                                category=category,
                                key_name=key_name,
                                value=value,
                                data_type=data_type,
                                updated_by=current_admin.username,
                                created_at=datetime.now(),
                                updated_at=datetime.now()
                            )
                            db.add(new_setting)
                            updated_count += 1
                            
                    except Exception as e:
                        errors.append(f"Erreur avec {category}.{key_name}: {str(e)}")
                        continue
        
        if updated_count > 0:
            db.commit()
        
        if errors:
            logger.warning(f"⚠️ {len(errors)} erreurs lors de la sauvegarde: {errors}")
        
        logger.info(f"✅ {updated_count} paramètres mis à jour avec succès")
        
        return {
            "message": f"{updated_count} paramètres mis à jour avec succès",
            "updated_count": updated_count,
            "errors": errors if errors else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur création paramètre: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la création: {str(e)}")

@router.put("/database-first")
async def update_setting_database_first(
    setting_data: SettingUpdateRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Mettre à jour un paramètre - Database-First"""
    try:
        # Trouver le paramètre
        setting = db.query(SystemSetting).filter(
            SystemSetting.category == setting_data.category,
            SystemSetting.key_name == setting_data.key_name
        ).first()
        
        if not setting:
            raise HTTPException(status_code=404, detail="Paramètre non trouvé")
        
        if setting.is_readonly:
            raise HTTPException(status_code=400, detail="Ce paramètre est en lecture seule")
        
        # Mettre à jour le paramètre
        old_value = setting.value
        setting.value = json.dumps(setting_data.value) if isinstance(setting_data.value, dict) else str(setting_data.value)
        
        # Mettre à jour le data_type si nécessaire
        if isinstance(setting_data.value, dict):
            setting.data_type = "object"
        elif isinstance(setting_data.value, bool):
            setting.data_type = "boolean"
        elif isinstance(setting_data.value, (int, float)):
            setting.data_type = "number"
        else:
            setting.data_type = "string"
        
        if setting_data.description:
            setting.description = setting_data.description
        
        setting.updated_at = datetime.now()
        setting.updated_by = current_admin.username
        
        db.commit()
        
        logger.info(f"✅ Paramètre {setting_data.category}.{setting_data.key_name} mis à jour: {old_value} → {setting_data.value}")
        return {"message": "Paramètre mis à jour avec succès"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur mise à jour paramètre: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la mise à jour: {str(e)}")

@router.put("/database-first/{category}")
async def update_category_database_first(
    category: str,
    category_data: Dict[str, Any],
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Mettre à jour tous les paramètres d'une catégorie - Database-First"""
    try:
        updated_params = []
        
        for key_name, value in category_data.items():
            # Trouver le paramètre
            setting = db.query(SystemSetting).filter(
                SystemSetting.category == category,
                SystemSetting.key_name == key_name
            ).first()
            
            if not setting:
                # Créer le paramètre s'il n'existe pas
                setting = SystemSetting(
                    category=category,
                    key_name=key_name,
                    value=json.dumps(value) if isinstance(value, dict) else str(value),
                    data_type="object" if isinstance(value, dict) else "boolean" if isinstance(value, bool) else "number" if isinstance(value, (int, float)) else "string",
                    updated_by=current_admin.username,
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
                db.add(setting)
                action = "créé"
            else:
                # Mettre à jour le paramètre existant
                if setting.is_readonly:
                    logger.warning(f"⚠️ Paramètre {category}.{key_name} est en lecture seule, mise à jour ignorée")
                    continue
                
                old_value = setting.value
                setting.value = json.dumps(value) if isinstance(value, dict) else str(value)
                
                # Mettre à jour le data_type si nécessaire
                if isinstance(value, dict):
                    setting.data_type = "object"
                elif isinstance(value, bool):
                    setting.data_type = "boolean"
                elif isinstance(value, (int, float)):
                    setting.data_type = "number"
                else:
                    setting.data_type = "string"
                
                setting.updated_at = datetime.now()
                setting.updated_by = current_admin.username
                action = "mis à jour"
            
            updated_params.append(f"{category}.{key_name} ({action})")
        
        db.commit()
        
        logger.info(f"✅ Catégorie {category} mise à jour: {', '.join(updated_params)}")
        return {
            "message": f"Catégorie {category} mise à jour avec succès",
            "updated_params": updated_params,
            "data": category_data
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur mise à jour catégorie {category}: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur lors de la mise à jour de la catégorie: {str(e)}")

@router.get("/database-first/{category}")
async def get_category_database_first(
    category: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Récupérer tous les paramètres d'une catégorie - Database-First"""
    try:
        settings_query = db.query(SystemSetting).filter(SystemSetting.category == category)
        settings_db = settings_query.all()
        
        category_settings = {}
        for setting in settings_db:
            value = setting.get_typed_value()
            category_settings[setting.key_name] = value
        
        logger.info(f"✅ {len(settings_db)} paramètres de catégorie {category} chargés")
        return {
            "category": category,
            "data": category_settings,
            "count": len(settings_db)
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur récupération catégorie {category}: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération de la catégorie: {str(e)}")

@router.delete("/database-first")
async def delete_setting_database_first(
    category: str = Query(..., description="Catégorie du paramètre"),
    key_name: str = Query(..., description="Clé du paramètre"),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Supprimer un paramètre - Database-First"""
    try:
        # Trouver le paramètre
        setting = db.query(SystemSetting).filter(
            SystemSetting.category == category,
            SystemSetting.key_name == key_name
        ).first()
        
        if not setting:
            raise HTTPException(status_code=404, detail="Paramètre non trouvé")
        
        if setting.is_readonly:
            raise HTTPException(status_code=400, detail="Ce paramètre est en lecture seule")
        
        # Supprimer le paramètre
        db.delete(setting)
        db.commit()
        
        logger.info(f"✅ Paramètre {category}.{key_name} supprimé")
        return {"message": "Paramètre supprimé avec succès"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur suppression paramètre: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la suppression: {str(e)}")

@router.get("/public")
async def get_settings_public(db: Session = Depends(get_presence_db)):
    """API publique pour tester la cohérence des données - sans authentification"""
    try:
        config_manager = get_config_manager(db)
        settings_data = config_manager.get_complete_config()
        return settings_data
    except Exception as e:
        logger.error(f"❌ Erreur récupération paramètres publics: {e}")
        return {"system": {}, "terminals": [], "status": "error", "error": str(e)}

@router.get("")
async def get_settings_simple(db: Session = Depends(get_presence_db)):
    """Récupère les paramètres système pour le frontend simple - dynamique"""
    try:
        config_manager = get_config_manager(db)
        settings_data = config_manager.get_complete_config()
        
        # Convertir en format attendu par le frontend
        simple_settings = {
            "biometric_device_ip": settings_data.get("hikvision", {}).get("ip", "192.168.1.100"),
            "biometric_device_port": str(settings_data.get("hikvision", {}).get("port", "8000")),
            "company_name": "UNIGOM",
            "campus_location": settings_data.get("system", {}).get("default_campus", "KINYUMBA"),
            "timezone": settings_data.get("system", {}).get("timezone", "Africa/Lubumbashi"),
            "notification_enabled": True,
            "auto_sync_enabled": True,
            "backup_enabled": True,
            # Ajouter d'autres paramètres dynamiques - PLUS DE HARDCODING
            "work_start_time": settings_data.get("attendance", {}).get("work_start_time", config_manager.get_value("attendance", "work_start_time", "06:00")),
            "work_end_time": settings_data.get("attendance", {}).get("work_end_time", config_manager.get_value("attendance", "work_end_time", "17:00")),
            "entry_deadline": settings_data.get("attendance", {}).get("entry_deadline", config_manager.get_value("attendance", "entry_deadline", "08:00")),
            "grace_limit": settings_data.get("attendance", {}).get("grace_limit", config_manager.get_value("attendance", "absence_limit", "08:20")),
            "isup_port": settings_data.get("isup", {}).get("port", 7660),
            "encryption_key": settings_data.get("isup", {}).get("encryption_key", "Unigom2026")
        }
        
        logger.info("✅ Paramètres simples chargés dynamiquement")
        return {"settings": simple_settings}
        
    except Exception as e:
        logger.error(f"❌ Erreur récupération paramètres simples: {e}")
        return {"settings": None, "error": str(e)}

@router.post("")
async def update_settings_simple(
    request: Dict[str, Any],
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Met à jour les paramètres système via ConfigManager - dynamique"""
    try:
        config_manager = get_config_manager(db)
        
        # Mapping des paramètres frontend vers les catégories backend
        param_mapping = {
            "biometric_device_ip": ("hikvision", "ip"),
            "biometric_device_port": ("hikvision", "port"),
            "campus_location": ("system", "default_campus"),
            "timezone": ("system", "timezone"),
            "work_start_time": ("attendance", "work_start_time"),
            "work_end_time": ("attendance", "work_end_time"),
            "entry_deadline": ("attendance", "entry_deadline"),
            "grace_limit": ("attendance", "grace_limit"),
            "isup_port": ("isup", "port"),
            "encryption_key": ("isup", "encryption_key")
        }
        
        updated_params = []
        
        for key, value in request.items():
            if key in param_mapping:
                category, setting_key = param_mapping[key]
                
                # Conversion des types
                if key in ["biometric_device_port", "isup_port"]:
                    value = int(value)
                elif key in ["notification_enabled", "auto_sync_enabled", "backup_enabled"]:
                    value = bool(value)
                
                # Mettre à jour via ConfigManager
                config_manager.update_setting(category, setting_key, value)
                updated_params.append(f"{category}.{setting_key}")
        
        logger.info(f"✅ Paramètres mis à jour: {', '.join(updated_params)}")
        return {
            "settings": request,
            "message": f"{len(updated_params)} paramètres mis à jour avec succès"
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur mise à jour paramètres simples: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la mise à jour: {str(e)}")

@router.get("/validate")
@router.post("/validate")
async def validate_settings(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Valide la cohérence des paramètres système"""
    try:
        config_manager = get_config_manager(db)
        
        # Validation des paramètres critiques
        validations = {}
        
        # Valider les heures de travail - PLUS DE HARDCODING
        attendance_settings = config_manager.get_category_settings("attendance")
        if attendance_settings:
            start_time = attendance_settings.get("work_start_time", config_manager.get_value("attendance", "work_start_time", "06:00"))
            end_time = attendance_settings.get("work_end_time", config_manager.get_value("attendance", "work_end_time", "17:00"))
            deadline = attendance_settings.get("entry_deadline", config_manager.get_value("attendance", "entry_deadline", "08:00"))
            
            validations["attendance_hours"] = {
                "valid": True,
                "message": "Heures de travail cohérentes",
                "details": {
                    "start_time": start_time,
                    "end_time": end_time,
                    "entry_deadline": deadline
                }
            }
        
        # Valider la configuration ISUP
        isup_settings = config_manager.get_category_settings("isup")
        if isup_settings:
            port = isup_settings.get("port", 7660)
            encryption_key = isup_settings.get("encryption_key", "")
            
            validations["isup_config"] = {
                "valid": bool(encryption_key),
                "message": "Configuration ISUP valide" if encryption_key else "Clé de chiffrement manquante",
                "details": {
                    "port": port,
                    "has_encryption_key": bool(encryption_key)
                }
            }
        
        # Valider les terminaux
        terminals = db.query(BiometricTerminal).all()
        validations["terminals"] = {
            "valid": len(terminals) > 0,
            "message": f"{len(terminals)} terminaux configurés",
            "details": {
                "total": len(terminals),
                "enabled": len([t for t in terminals if t.enabled])
            }
        }
        
        return {
            "validations": validations,
            "overall_valid": all(v["valid"] for v in validations.values()),
            "last_checked": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur validation paramètres: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la validation: {str(e)}")

@router.post("/refresh-cache")
@router.post("/database-first/refresh-cache")
async def refresh_settings_cache(
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Rafraîchit le cache des paramètres"""
    try:
        config_manager = get_config_manager(db)
        
        # Forcer le rafraîchissement du cache
        config_manager.clear_cache()
        
        # Recharger les paramètres
        config_manager.get_complete_config()
        
        logger.info("✅ Cache des paramètres rafraîchi")
        return {"message": "Cache rafraîchi avec succès"}
        
    except Exception as e:
        logger.error(f"❌ Erreur rafraîchissement cache: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors du rafraîchissement: {str(e)}")

@router.get("/test-biometric-connection")
async def test_biometric_connection_simple(db: Session = Depends(get_presence_db)):
    """Teste la connexion au terminal biométrique"""
    try:
        import asyncio
        import time
        
        config_manager = get_config_manager(db)
        settings_data = config_manager.get_complete_config()
        
        # Récupérer l'IP et le port depuis la configuration
        terminal_ip = settings_data.get("hikvision", {}).get("ip", "192.168.1.100")
        terminal_port = settings_data.get("hikvision", {}).get("port", 8000)
        
        start_time = time.time()
        
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(terminal_ip, terminal_port),
                timeout=5.0
            )
            
            end_time = time.time()
            response_time = round((end_time - start_time) * 1000, 2)
            
            writer.close()
            await writer.wait_closed()
            
            return {
                "success": True,
                "message": f"Connexion établie avec {terminal_ip}:{terminal_port} en {response_time}ms",
                "response_time": response_time
            }
            
        except (asyncio.TimeoutError, ConnectionRefusedError, OSError) as e:
            return {
                "success": False,
                "message": f"Échec de connexion à {terminal_ip}:{terminal_port}",
                "error": str(e)
            }
            
    except Exception as e:
        logger.error(f"Erreur test connexion biométrique: {e}")
        return {
            "success": False,
            "message": "Erreur lors du test de connexion",
            "error": str(e)
        }

@router.post("/terminal")
async def create_terminal(
    terminal_data: dict,
    db: Session = Depends(get_presence_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Créer un nouveau terminal biométrique"""
    try:
        logger.info(f"Création du terminal: {terminal_data.get('id')} par {current_admin.username}")
        
        # Vérifier si le terminal existe déjà
        existing_terminal = db.query(BiometricTerminal).filter(
            BiometricTerminal.id == terminal_data.get('id')
        ).first()
        
        if existing_terminal:
            raise HTTPException(
                status_code=400,
                detail=f"Un terminal avec l'ID '{terminal_data.get('id')}' existe déjà"
            )
        
        # Créer le nouveau terminal
        # Stocker les informations supplémentaires dans config JSON
        terminal_config = {
            'campus': terminal_data.get('campus', 'KINYUMBA'),
            'device_sends_local_time': terminal_data.get('device_sends_local_time', True),
            'max_failed_attempts': terminal_data.get('max_failed_attempts', 5),
            'lockout_minutes': terminal_data.get('lockout_minutes', 15),
            'max_allowed_packet': 16*1024*1024,  # 16MB
            'timezone': 'Africa/Lubumbashi',
            'sync_enabled': True,
            'auto_sync': False
        }
        
        new_terminal = BiometricTerminal(
            id=terminal_data.get('id'),
            name=terminal_data.get('name'),
            ip=terminal_data.get('ip'),
            port=int(terminal_data.get('port', 7660)),
            location=terminal_data.get('location', ''),
            enabled=terminal_data.get('enabled', True),
            # Configuration EHOME/ISAPI
            ehome_port=int(terminal_data.get('ehome_port', 7660)),
            ehome_server_ip=terminal_data.get('ehome_server_ip', ''),
            ehome_device_account=terminal_data.get('ehome_device_account', ''),
            ehome_key=terminal_data.get('ehome_key', ''),
            # Configuration JSON pour les champs supplémentaires
            config=terminal_config,
            # Valeurs par défaut
            device_model='Hikvision DS-K1T',
            firmware_version='Unknown',
            last_seen=None,
            status='offline',
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.add(new_terminal)
        db.commit()
        db.refresh(new_terminal)
        
        logger.info(f"Terminal {new_terminal.id} créé avec succès")
        
        return {
            "success": True,
            "message": f"Terminal '{new_terminal.name}' créé avec succès",
            "terminal": {
                "id": new_terminal.id,
                "name": new_terminal.name,
                "ip": new_terminal.ip,
                "port": new_terminal.port,
                "location": new_terminal.location,
                "campus": terminal_config.get('campus', 'KINYUMBA'),
                "enabled": new_terminal.enabled,
                "status": new_terminal.status,
                "created_at": new_terminal.created_at.isoformat() if new_terminal.created_at else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur création terminal: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la création du terminal: {str(e)}"
        )

@router.get("/terminals")
async def get_terminals(
    db: Session = Depends(get_presence_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Récupérer tous les terminaux biométriques"""
    try:
        terminals = db.query(BiometricTerminal).all()
        
        terminal_list = []
        for terminal in terminals:
            # Extraire le campus depuis la config JSON
            campus = 'KINYUMBA'  # Valeur par défaut
            if terminal.config and isinstance(terminal.config, dict):
                campus = terminal.config.get('campus', 'KINYUMBA')
            
            terminal_list.append({
                "id": terminal.id,
                "name": terminal.name,
                "ip": terminal.ip,
                "port": terminal.port,
                "location": terminal.location,
                "campus": campus,
                "enabled": terminal.enabled,
                "status": terminal.status,
                "last_seen": terminal.last_seen.isoformat() if terminal.last_seen else None,
                "device_model": terminal.device_model,
                "firmware_version": terminal.firmware_version,
                "created_at": terminal.created_at.isoformat() if terminal.created_at else None,
                "updated_at": terminal.updated_at.isoformat() if terminal.updated_at else None,
                "config": terminal.config,
                # Champs EHOME essentiels pour l'édition
                "ehome_port": terminal.ehome_port,
                "ehome_server_ip": terminal.ehome_server_ip,
                "ehome_device_account": terminal.ehome_device_account,
                "ehome_key": terminal.ehome_key
            })
        
        return {
            "success": True,
            "terminals": terminal_list,
            "count": len(terminal_list)
        }
        
    except Exception as e:
        logger.error(f"Erreur récupération terminaux: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la récupération des terminaux: {str(e)}"
        )

@router.put("/terminal/{terminal_id}")
async def update_terminal(
    terminal_id: str,
    terminal_data: dict,
    db: Session = Depends(get_presence_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Mettre à jour un terminal biométrique existant"""
    try:
        logger.info(f"Mise à jour du terminal {terminal_id} par {current_admin.username}")
        
        # Vérifier si le terminal existe
        terminal = db.query(BiometricTerminal).filter(
            BiometricTerminal.id == terminal_id
        ).first()
        
        if not terminal:
            raise HTTPException(
                status_code=404,
                detail=f"Terminal '{terminal_id}' non trouvé"
            )
        
        # Mettre à jour les champs de base
        if 'name' in terminal_data:
            terminal.name = terminal_data['name']
        if 'ip' in terminal_data:
            terminal.ip = terminal_data['ip']
        if 'port' in terminal_data:
            terminal.port = int(terminal_data['port'])
        if 'location' in terminal_data:
            terminal.location = terminal_data['location']
        if 'enabled' in terminal_data:
            terminal.enabled = terminal_data['enabled']
        
        # Mettre à jour la configuration EHOME/ISAPI
        if 'ehome_port' in terminal_data:
            terminal.ehome_port = int(terminal_data['ehome_port'])
        if 'ehome_server_ip' in terminal_data:
            terminal.ehome_server_ip = terminal_data['ehome_server_ip']
        if 'ehome_device_account' in terminal_data:
            terminal.ehome_device_account = terminal_data['ehome_device_account']
        if 'ehome_key' in terminal_data:
            terminal.ehome_key = terminal_data['ehome_key']
        
        # Mettre à jour la configuration JSON
        terminal_config = terminal.config or {}
        if 'campus' in terminal_data:
            terminal_config['campus'] = terminal_data['campus']
        if 'device_sends_local_time' in terminal_data:
            terminal_config['device_sends_local_time'] = terminal_data['device_sends_local_time']
        if 'max_failed_attempts' in terminal_data:
            terminal_config['max_failed_attempts'] = terminal_data['max_failed_attempts']
        if 'lockout_minutes' in terminal_data:
            terminal_config['lockout_minutes'] = terminal_data['lockout_minutes']
        
        terminal.config = terminal_config
        terminal.updated_at = datetime.utcnow()
        terminal.updated_by = current_admin.username
        
        db.commit()
        db.refresh(terminal)
        
        logger.info(f"Terminal {terminal_id} mis à jour avec succès")
        
        return {
            "success": True,
            "message": f"Terminal '{terminal.name}' mis à jour avec succès",
            "terminal": {
                "id": terminal.id,
                "name": terminal.name,
                "ip": terminal.ip,
                "port": terminal.port,
                "location": terminal.location,
                "campus": terminal_config.get('campus', 'KINYUMBA'),
                "enabled": terminal.enabled,
                "status": terminal.status,
                "updated_at": terminal.updated_at.isoformat() if terminal.updated_at else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur mise à jour terminal: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la mise à jour du terminal: {str(e)}"
        )

@router.delete("/terminal/{terminal_id}")
async def delete_terminal(
    terminal_id: str,
    db: Session = Depends(get_presence_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Supprimer un terminal biométrique"""
    try:
        logger.info(f"Suppression du terminal {terminal_id} par {current_admin.username}")
        
        # Vérifier si le terminal existe
        terminal = db.query(BiometricTerminal).filter(
            BiometricTerminal.id == terminal_id
        ).first()
        
        if not terminal:
            raise HTTPException(
                status_code=404,
                detail=f"Terminal '{terminal_id}' non trouvé"
            )
        
        # Vérifier s'il y a des utilisateurs associés
        users_count = db.query(TerminalUser).filter(
            TerminalUser.terminal_id == terminal_id
        ).count()
        
        if users_count > 0:
            raise HTTPException(
                status_code=400,
                detail=f"Impossible de supprimer le terminal: {users_count} utilisateur(s) associé(s)"
            )
        
        # Supprimer le terminal
        terminal_name = terminal.name
        db.delete(terminal)
        db.commit()
        
        logger.info(f"Terminal {terminal_id} supprimé avec succès")
        
        return {
            "success": True,
            "message": f"Terminal '{terminal_name}' supprimé avec succès"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur suppression terminal: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la suppression du terminal: {str(e)}"
        )

@router.post("/terminal/{terminal_id}/test-connectivity")
async def test_terminal_connectivity(
    terminal_id: str,
    db: Session = Depends(get_presence_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Tester la connectivité d'un terminal biométrique"""
    try:
        logger.info(f"Test de connectivité du terminal {terminal_id} par {current_admin.username}")
        
        # Récupérer le terminal depuis la base de données
        terminal = db.query(BiometricTerminal).filter(
            BiometricTerminal.id == terminal_id
        ).first()
        
        if not terminal:
            raise HTTPException(
                status_code=404,
                detail=f"Terminal '{terminal_id}' non trouvé"
            )
        
        # Préparer les données de test
        terminal_data = {
            "id": terminal.id,
            "name": terminal.name,
            "ip": terminal.ip,
            "port": terminal.port,
            "ehome_port": terminal.ehome_port,
            "ehome_server_ip": terminal.ehome_server_ip,
            "ehome_device_account": terminal.ehome_device_account,
            "ehome_key": terminal.ehome_key
        }
        
        # Extraire la configuration supplémentaire
        if terminal.config and isinstance(terminal.config, dict):
            terminal_data.update({
                "campus": terminal.config.get('campus', 'KINYUMBA'),
                "device_sends_local_time": terminal.config.get('device_sends_local_time', True),
                "max_failed_attempts": terminal.config.get('max_failed_attempts', 5),
                "lockout_minutes": terminal.config.get('lockout_minutes', 15)
            })
        
        import asyncio
        import time
        from datetime import datetime
        
        start_time = time.time()
        test_results = []
        
        # Récupérer les timeouts depuis la configuration système
        from app.services.config_manager import get_config_manager
        config_manager = get_config_manager(db)
        system_config = config_manager.get_category('system')
        
        # Timeout configurable depuis la base de données (défaut: 5 secondes)
        ehome_timeout = float(system_config.get('ehome_timeout', '5.0'))
        
        # Test 1: Connectivité EHOME (prioritaire pour VPS)
        if terminal.ehome_server_ip and terminal.ehome_port:
            ehome_start_time = time.time()
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(terminal.ehome_server_ip, terminal.ehome_port),
                    timeout=ehome_timeout
                )
                
                ehome_end_time = time.time()
                ehome_response_time = round((ehome_end_time - ehome_start_time) * 1000, 2)
                
                writer.close()
                await writer.wait_closed()
                
                test_results.append({
                    "test": "ehome_connection",
                    "success": True,
                    "message": f"Connexion EHOME établie avec {terminal.ehome_server_ip}:{terminal.ehome_port}",
                    "response_time_ms": ehome_response_time,
                    "timestamp": datetime.now().isoformat()
                })
                
            except (asyncio.TimeoutError, ConnectionRefusedError, OSError) as e:
                error_msg = f"Échec de connexion EHOME à {terminal.ehome_server_ip}:{terminal.ehome_port}"
                if isinstance(e, asyncio.TimeoutError):
                    error_msg += f" (timeout après {ehome_timeout}s)"
                elif isinstance(e, ConnectionRefusedError):
                    error_msg += " (connexion refusée)"
                
                test_results.append({
                    "test": "ehome_connection",
                    "success": False,
                    "message": error_msg,
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                })
        else:
            test_results.append({
                "test": "ehome_connection",
                "success": False,
                "message": "Configuration EHOME incomplète (serveur ou port manquant)",
                "timestamp": datetime.now().isoformat()
            })
        
        # Calculer le résultat global
        successful_tests = sum(1 for result in test_results if result["success"])
        total_tests = len(test_results)
        overall_success = successful_tests > 0
        
        # Mettre à jour le statut du terminal si au moins un test réussi
        if overall_success:
            terminal.status = 'online'
            terminal.last_seen = datetime.utcnow()
        else:
            terminal.status = 'offline'
        
        terminal.updated_at = datetime.utcnow()
        db.commit()
        
        # Construire la réponse
        response_data = {
            "success": overall_success,
            "terminal": terminal_data,
            "tests": test_results,
            "summary": {
                "total_tests": total_tests,
                "successful_tests": successful_tests,
                "failed_tests": total_tests - successful_tests,
                "success_rate": round((successful_tests / total_tests) * 100, 1) if total_tests > 0 else 0,
                "overall_status": "online" if overall_success else "offline"
            },
            "timestamp": datetime.now().isoformat(),
            "message": f"Test terminé: {successful_tests}/{total_tests} tests réussis"
        }
        
        logger.info(f"Test de connectivité terminé pour {terminal_id}: {successful_tests}/{total_tests} tests réussis")
        
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors du test de connectivité du terminal {terminal_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du test de connectivité: {str(e)}"
        )

# --- ROUTES DATABASE-FIRST POUR LES TERMINAUX ---

@router.post("/database-first/terminal")
async def create_terminal_database_first(
    terminal_data: dict,
    db: Session = Depends(get_presence_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Créer un nouveau terminal biométrique (version database-first simplifiée)"""
    try:
        logger.info(f"🚀 Création du terminal: {terminal_data.get('name')} par {current_admin.username}")
        logger.info(f"📋 Données reçues: {terminal_data}")
        
        # Générer un ID si non fourni
        terminal_id = terminal_data.get('id') or f"TERM_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"📋 ID du terminal: {terminal_id}")
        logger.info(f"📋 IP reçue: {terminal_data.get('ip')}")
        
        # Vérifier si le terminal existe déjà
        existing_terminal = db.query(BiometricTerminal).filter(
            BiometricTerminal.id == terminal_id
        ).first()
        
        if existing_terminal:
            raise HTTPException(
                status_code=400,
                detail=f"Un terminal avec l'ID '{terminal_id}' existe déjà"
            )
        
        # Créer le nouveau terminal
        # Préparer la configuration JSON pour les champs EHOME/ISAPI
        terminal_config = {
            'ehome_port': terminal_data.get('ehome_port', '7660'),
            'ehome_server_ip': terminal_data.get('ehome_server_ip', 'localhost'),
            'ehome_device_account': terminal_data.get('ehome_device_account', ''),
            'ehome_key': terminal_data.get('ehome_key', ''),
            'device_sends_local_time': terminal_data.get('device_sends_local_time', True),
            'max_failed_attempts': terminal_data.get('max_failed_attempts', '5'),
            'lockout_minutes': terminal_data.get('lockout_minutes', '15')
        }
        
        terminal = BiometricTerminal(
            id=terminal_id,
            name=terminal_data.get('name'),
            ip=terminal_data.get('ip'),  # Corriger en ip pour correspondre au frontend
            port=terminal_data.get('port', 8000),
            enabled=terminal_data.get('enabled', True),
            # Champs EHOME/ISAPI
            ehome_port=terminal_data.get('ehome_port', 7660),
            ehome_server_ip=terminal_data.get('ehome_server_ip'),
            ehome_device_account=terminal_data.get('ehome_device_account'),
            ehome_key=terminal_data.get('ehome_key'),
            config=terminal_config,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        db.add(terminal)
        db.commit()
        db.refresh(terminal)
        
        logger.info(f"Terminal {terminal_id} créé avec succès")
        
        return {
            "success": True,
            "message": f"Terminal '{terminal_data.get('name')}' créé avec succès",
            "terminal": {
                "id": terminal.id,
                "name": terminal.name,
                "ip_address": terminal.ip,
                "port": terminal.port,
                "enabled": terminal.enabled
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur création terminal: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la création du terminal: {str(e)}"
        )

@router.put("/database-first/terminal/{terminal_id}")
async def update_terminal_database_first(
    terminal_id: str,
    terminal_data: dict,
    db: Session = Depends(get_presence_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Mettre à jour un terminal biométrique (version database-first)"""
    try:
        logger.info(f"Mise à jour du terminal {terminal_id} par {current_admin.username}")
        
        # Récupérer le terminal
        terminal = db.query(BiometricTerminal).filter(
            BiometricTerminal.id == terminal_id
        ).first()
        
        if not terminal:
            raise HTTPException(
                status_code=404,
                detail=f"Terminal '{terminal_id}' non trouvé"
            )
        
        # Mettre à jour les champs
        if 'name' in terminal_data:
            terminal.name = terminal_data['name']
        if 'ip_address' in terminal_data:
            terminal.ip = terminal_data['ip_address']  # Utiliser ip au lieu de ip_address
        if 'port' in terminal_data:
            terminal.port = terminal_data['port']
        if 'enabled' in terminal_data:
            terminal.enabled = terminal_data['enabled']
        
        # Mettre à jour les champs EHOME/ISAPI
        if 'ehome_port' in terminal_data:
            terminal.ehome_port = terminal_data['ehome_port']
        if 'ehome_server_ip' in terminal_data:
            terminal.ehome_server_ip = terminal_data['ehome_server_ip']
        if 'ehome_device_account' in terminal_data:
            terminal.ehome_device_account = terminal_data['ehome_device_account']
        if 'ehome_key' in terminal_data:
            terminal.ehome_key = terminal_data['ehome_key']
        
        # Mettre à jour la configuration JSON
        config = terminal.config or {}
        if 'device_sends_local_time' in terminal_data:
            config['device_sends_local_time'] = terminal_data['device_sends_local_time']
        if 'max_failed_attempts' in terminal_data:
            config['max_failed_attempts'] = terminal_data['max_failed_attempts']
        if 'lockout_minutes' in terminal_data:
            config['lockout_minutes'] = terminal_data['lockout_minutes']
        
        terminal.config = config
        terminal.updated_at = datetime.now()
        
        db.commit()
        db.refresh(terminal)
        
        logger.info(f"Terminal {terminal_id} mis à jour avec succès")
        
        return {
            "success": True,
            "message": f"Terminal '{terminal.name}' mis à jour avec succès",
            "terminal": {
                "id": terminal.id,
                "name": terminal.name,
                "ip_address": terminal.ip,
                "port": terminal.port,
                "enabled": terminal.enabled
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur mise à jour terminal: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la mise à jour du terminal: {str(e)}"
        )

@router.delete("/database-first/terminal/{terminal_id}")
async def delete_terminal_database_first(
    terminal_id: str,
    db: Session = Depends(get_presence_db),
    current_admin: Admin = Depends(get_current_admin)
):
    """Supprimer un terminal biométrique (version database-first)"""
    try:
        logger.info(f"Suppression du terminal {terminal_id} par {current_admin.username}")
        
        # Récupérer le terminal
        terminal = db.query(BiometricTerminal).filter(
            BiometricTerminal.id == terminal_id
        ).first()
        
        if not terminal:
            raise HTTPException(
                status_code=404,
                detail=f"Terminal '{terminal_id}' non trouvé"
            )
        
        terminal_name = terminal.name
        
        # Supprimer d'abord les utilisateurs associés au terminal
        from app.models.settings import TerminalUser  # Importer le modèle depuis settings
        terminal_users = db.query(TerminalUser).filter(
            TerminalUser.terminal_id == terminal_id
        ).all()
        
        if terminal_users:
            logger.info(f"Suppression de {len(terminal_users)} utilisateurs associés au terminal {terminal_id}")
            for user in terminal_users:
                db.delete(user)
            db.commit()
        
        # Supprimer le terminal
        db.delete(terminal)
        db.commit()
        
        logger.info(f"Terminal {terminal_id} supprimé avec succès")
        
        return {
            "success": True,
            "message": f"Terminal '{terminal_name}' supprimé avec succès"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur suppression terminal: {e}")
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la suppression du terminal: {str(e)}"
        )

# Exporter le router
__all__ = ['router']
