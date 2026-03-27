"""
API Hikvision - Endpoints pour le service biométrique
==================================================

Endpoints REST pour la gestion du service Hikvision
Intégration complète avec BiometricService
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

from app.database import get_db
from app.services.hikvision_service import get_hikvision_service
from app.services.config_manager import get_config_manager
from pydantic import BaseModel

# Configuration logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/hikvision", tags=["hikvision"])

# Pydantic models
class ServiceStatusResponse(BaseModel):
    """Modèle pour la réponse du statut du service"""
    sdk_initialized: bool
    service_running: bool
    event_processor_active: bool
    simulation_mode: bool
    timezone: Optional[str]
    uptime: Optional[str]
    last_event: Optional[Dict[str, Any]]

class TerminalConfig(BaseModel):
    """Modèle pour la configuration d'un terminal"""
    device_id: str
    name: str
    location: str
    campus: str
    enabled: bool
    config: Dict[str, Any]

class EventSimulationRequest(BaseModel):
    """Modèle pour la simulation d'événements"""
    device_id: str
    card_number: str
    event_type: str  # check_in, check_out
    timestamp: Optional[datetime]

class ServiceConfigRequest(BaseModel):
    """Modèle pour la configuration du service"""
    auto_start: bool = True
    simulation_mode: bool = False
    log_level: str = "INFO"
    max_workers: int = 5

@router.get("/status", response_model=ServiceStatusResponse)
async def get_service_status(db: Session = Depends(get_db)):
    """
    Obtenir le statut du service Hikvision
    """
    try:
        hikvision_service = get_hikvision_service(db)
        status = hikvision_service.get_service_status()
        
        # Ajouter des informations supplémentaires
        status["uptime"] = str(datetime.now() - datetime.now().replace(hour=0, minute=0, second=0, microsecond=0))
        status["last_event"] = None  # TODO: Implémenter le suivi du dernier événement
        
        return ServiceStatusResponse(**status)
        
    except Exception as e:
        logger.error(f"Erreur获取服务状态: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur获取服务状态: {str(e)}")

@router.post("/start")
async def start_service(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Démarrer le service Hikvision
    """
    try:
        hikvision_service = get_hikvision_service(db)
        
        if hikvision_service.is_running:
            return {"message": "Service déjà en cours d'exécution", "status": "running"}
        
        # Démarrer en arrière-plan
        background_tasks.add_task(hikvision_service.start_service)
        
        logger.info("Service Hikvision démarré")
        return {"message": "Service Hikvision démarré avec succès", "status": "started"}
        
    except Exception as e:
        logger.error(f"Erreur démarrage service: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur démarrage service: {str(e)}")

@router.post("/stop")
async def stop_service(db: Session = Depends(get_db)):
    """
    Arrêter le service Hikvision
    """
    try:
        hikvision_service = get_hikvision_service(db)
        hikvision_service.stop_service()
        
        logger.info("Service Hikvision arrêté")
        return {"message": "Service Hikvision arrêté avec succès", "status": "stopped"}
        
    except Exception as e:
        logger.error(f"Erreur arrêt service: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur arrêt service: {str(e)}")

@router.post("/restart")
async def restart_service(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Redémarrer le service Hikvision
    """
    try:
        hikvision_service = get_hikvision_service(db)
        
        # Arrêter
        hikvision_service.stop_service()
        
        # Redémarrer en arrière-plan
        background_tasks.add_task(hikvision_service.start_service)
        
        logger.info("Service Hikvision redémarré")
        return {"message": "Service Hikvision redémarré avec succès", "status": "restarted"}
        
    except Exception as e:
        logger.error(f"Erreur redémarrage service: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur redémarrage service: {str(e)}")

@router.get("/terminals")
async def get_terminals(db: Session = Depends(get_db)):
    """
    Obtenir la liste des terminaux configurés
    """
    try:
        config_manager = get_config_manager(db)
        terminals_config = config_manager.get_category('biometric_terminals', {})
        
        terminals = []
        for device_id, config in terminals_config.items():
            terminals.append({
                "device_id": device_id,
                "name": config.get("name", "Unknown"),
                "location": config.get("location", "Unknown"),
                "campus": config.get("campus", "Unknown"),
                "enabled": config.get("enabled", False),
                "config": config.get("config", {})
            })
        
        return {"terminals": terminals, "total": len(terminals)}
        
    except Exception as e:
        logger.error(f"Erreur获取终端列表: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur获取终端列表: {str(e)}")

@router.post("/terminals", response_model=Dict[str, Any])
async def create_terminal(terminal: TerminalConfig, db: Session = Depends(get_db)):
    """
    Créer ou mettre à jour un terminal
    """
    try:
        config_manager = get_config_manager(db)
        
        # Préparer la configuration
        terminal_config = {
            "name": terminal.name,
            "location": terminal.location,
            "campus": terminal.campus,
            "enabled": terminal.enabled,
            "config": terminal.config
        }
        
        # Sauvegarder via ConfigManager
        success = config_manager.set_value(
            'biometric_terminals', 
            terminal.device_id, 
            terminal_config
        )
        
        if success:
            logger.info(f"Terminal créé/mis à jour: {terminal.device_id}")
            return {
                "message": f"Terminal {terminal.device_id} configuré avec succès",
                "device_id": terminal.device_id,
                "config": terminal_config
            }
        else:
            raise HTTPException(status_code=500, detail="Erreur sauvegarde configuration terminal")
        
    except Exception as e:
        logger.error(f"Erreur création terminal: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur création terminal: {str(e)}")

@router.delete("/terminals/{device_id}")
async def delete_terminal(device_id: str, db: Session = Depends(get_db)):
    """
    Supprimer un terminal
    """
    try:
        config_manager = get_config_manager(db)
        
        # Supprimer via ConfigManager
        success = config_manager.delete_value('biometric_terminals', device_id)
        
        if success:
            logger.info(f"Terminal supprimé: {device_id}")
            return {"message": f"Terminal {device_id} supprimé avec succès"}
        else:
            raise HTTPException(status_code=404, detail=f"Terminal {device_id} non trouvé")
        
    except Exception as e:
        logger.error(f"Erreur suppression terminal: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur suppression terminal: {str(e)}")

@router.post("/simulate-event")
async def simulate_event(event: EventSimulationRequest, db: Session = Depends(get_db)):
    """
    Simuler un événement biométrique (pour les tests)
    """
    try:
        hikvision_service = get_hikvision_service(db)
        
        if not hikvision_service.event_processor:
            raise HTTPException(status_code=400, detail="Service non initialisé")
        
        # Créer l'événement XML
        timestamp = event.timestamp or datetime.now()
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<AlarmInfo>
    <cardNumber>{event.card_number}</cardNumber>
    <deviceID>{event.device_id}</deviceID>
    <time>{timestamp.strftime('%Y-%m-%d %H:%M:%S')}</time>
    <eventType>{event.event_type}</eventType>
</AlarmInfo>"""
        
        # Traiter l'événement
        from app.services.hikvision_service import HikvisionEvent
        hikvision_event = HikvisionEvent(
            device_id=event.device_id,
            card_number=event.card_number,
            timestamp=timestamp,
            event_type=event.event_type,
            raw_xml=xml_content
        )
        
        result = hikvision_service.event_processor.process_event(hikvision_event)
        
        logger.info(f"Événement simulé traité: {result.get('status')}")
        return {
            "message": "Événement simulé traité avec succès",
            "event": {
                "device_id": event.device_id,
                "card_number": event.card_number,
                "event_type": event.event_type,
                "timestamp": timestamp.isoformat()
            },
            "result": result
        }
        
    except Exception as e:
        logger.error(f"Erreur simulation événement: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur simulation événement: {str(e)}")

@router.get("/events")
async def get_events(
    limit: int = 50,
    offset: int = 0,
    device_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Obtenir l'historique des événements récents
    """
    try:
        # TODO: Implémenter la table des événements
        # Pour l'instant, retourner les enregistrements de présence récents
        
        from app.models.production import Attendance
        
        query = db.query(Attendance)
        
        if device_id:
            query = query.filter(Attendance.device_id == device_id)
        
        events = query.order_by(Attendance.created_at.desc()).offset(offset).limit(limit).all()
        
        events_data = []
        for event in events:
            events_data.append({
                "id": event.id,
                "agent_uuid": event.agent_uuid,
                "device_id": event.device_id,
                "event_type": "check_in" if event.time_in and not event.time_out else "check_out",
                "timestamp": event.time_in.isoformat() if event.time_in else event.time_out.isoformat(),
                "status": event.status,
                "created_at": event.created_at.isoformat()
            })
        
        return {
            "events": events_data,
            "total": len(events_data),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error(f"Erreur获取事件历史: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur获取事件历史: {str(e)}")

@router.get("/statistics")
async def get_statistics(db: Session = Depends(get_db)):
    """
    Obtenir les statistiques du service Hikvision
    """
    try:
        from app.models.production import Attendance
        from sqlalchemy import func, extract
        
        # Statistiques générales
        total_attendances = db.query(Attendance).count()
        
        # Statistiques du jour
        today = datetime.now().date()
        today_attendances = db.query(Attendance).filter(
            func.date(Attendance.created_at) == today
        ).count()
        
        # Statistiques par terminal
        terminal_stats = db.query(
            Attendance.device_id,
            func.count(Attendance.id).label('count')
        ).group_by(Attendance.device_id).all()
        
        # Statistiques par statut
        status_stats = db.query(
            Attendance.status,
            func.count(Attendance.id).label('count')
        ).group_by(Attendance.status).all()
        
        return {
            "general": {
                "total_attendances": total_attendances,
                "today_attendances": today_attendances,
                "active_terminals": len(terminal_stats)
            },
            "by_terminal": [
                {"device_id": stat.device_id, "count": stat.count}
                for stat in terminal_stats
            ],
            "by_status": [
                {"status": stat.status, "count": stat.count}
                for stat in status_stats
            ]
        }
        
    except Exception as e:
        logger.error(f"Erreur获取统计信息: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur获取统计信息: {str(e)}")

@router.post("/config")
async def update_service_config(config: ServiceConfigRequest, db: Session = Depends(get_db)):
    """
    Mettre à jour la configuration du service
    """
    try:
        config_manager = get_config_manager(db)
        
        # Mettre à jour la configuration
        configs = {
            "auto_start": config.auto_start,
            "simulation_mode": config.simulation_mode,
            "log_level": config.log_level,
            "max_workers": config.max_workers
        }
        
        for key, value in configs.items():
            config_manager.set_value('hikvision_service', key, value)
        
        logger.info("Configuration service Hikvision mise à jour")
        return {"message": "Configuration mise à jour avec succès", "config": configs}
        
    except Exception as e:
        logger.error(f"Erreur mise à jour configuration: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur mise à jour configuration: {str(e)}")

@router.get("/config")
async def get_service_config(db: Session = Depends(get_db)):
    """
    Obtenir la configuration du service
    """
    try:
        config_manager = get_config_manager(db)
        
        config = config_manager.get_category('hikvision_service', {
            "auto_start": True,
            "simulation_mode": False,
            "log_level": "INFO",
            "max_workers": 5
        })
        
        return {"config": config}
        
    except Exception as e:
        logger.error(f"Erreur获取配置: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur获取配置: {str(e)}")

@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """
    Vérification de santé du service
    """
    try:
        hikvision_service = get_hikvision_service(db)
        status = hikvision_service.get_service_status()
        
        # Vérifier les composants critiques
        health_status = "healthy"
        issues = []
        
        if not status["sdk_initialized"]:
            health_status = "unhealthy"
            issues.append("SDK non initialisé")
        
        if not status["event_processor_active"]:
            health_status = "degraded"
            issues.append("Processeur d'événements inactif")
        
        # Vérifier la base de données
        try:
            db.execute("SELECT 1").scalar()
        except Exception as e:
            health_status = "unhealthy"
            issues.append(f"Erreur base de données: {str(e)}")
        
        return {
            "status": health_status,
            "timestamp": datetime.now().isoformat(),
            "service_status": status,
            "issues": issues
        }
        
    except Exception as e:
        logger.error(f"Erreur health check: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }
