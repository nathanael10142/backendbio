"""
API Settings - Configuration des paramètres de présence
Endpoints pour gérer les paramètres attendance depuis le frontend
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any
import logging

from app.database import get_presence_db
from app.services.config_manager import config_manager, get_config_manager
from app.models.settings import SystemSetting

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/settings/attendance", tags=["attendance-settings"])

@router.get("/")
async def get_attendance_settings(db: Session = Depends(get_presence_db)):
    """Récupère tous les paramètres de présence"""
    try:
        # Initialiser le config manager avec la base de données
        cm = get_config_manager(db)
        
        # Récupérer les paramètres attendance
        attendance_settings = cm.get_category_settings("attendance")
        
        return {
            "status": "success",
            "system": {
                "attendance": attendance_settings
            }
        }
    except Exception as e:
        logger.error(f"Erreur récupération paramètres attendance: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")

@router.post("/")
async def update_attendance_settings(
    payload: Dict[str, Any],
    db: Session = Depends(get_presence_db)
):
    """Met à jour les paramètres de présence"""
    try:
        if not payload.get("category") or payload["category"] != "attendance":
            raise HTTPException(status_code=400, detail="Catégorie invalide")
        
        settings = payload.get("settings", {})
        if not settings:
            raise HTTPException(status_code=400, detail="Paramètres manquants")
        
        # Initialiser le config manager
        cm = get_config_manager(db)
        
        # Mettre à jour chaque paramètre
        updated_count = 0
        for key, value in settings.items():
            if cm.update_setting("attendance", key, value):
                updated_count += 1
                logger.info(f"Paramètre attendance.{key} mis à jour: {value}")
        
        if updated_count == 0:
            raise HTTPException(status_code=400, detail="Aucun paramètre mis à jour")
        
        return {
            "status": "success",
            "message": f"{updated_count} paramètre(s) mis à jour avec succès",
            "updated_count": updated_count
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur mise à jour paramètres attendance: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")

@router.get("/work-days")
async def get_work_days(db: Session = Depends(get_presence_db)):
    """Récupère spécifiquement les jours ouvrables"""
    try:
        cm = get_config_manager(db)
        work_days = cm.get_value("attendance", "work_days", [1, 2, 3, 4, 5])
        
        return {
            "status": "success",
            "work_days": work_days,
            "day_names": {
                1: "Lundi", 2: "Mardi", 3: "Mercredi", 
                4: "Jeudi", 5: "Vendredi", 6: "Samedi", 7: "Dimanche"
            }
        }
    except Exception as e:
        logger.error(f"Erreur récupération jours ouvrables: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")

@router.post("/reset-defaults")
async def reset_to_defaults(db: Session = Depends(get_presence_db)):
    """Réinitialise aux valeurs par défaut"""
    try:
        cm = get_config_manager(db)
        
        defaults = {
            "work_days": [1, 2, 3, 4, 5],  # Lundi-Vendredi
            "work_start_time": "08:00",
            "end_time": "17:00",
            "grace_period_minutes": 30,
            "late_threshold": 15,
            "auto_mark_absent": True
        }
        
        updated_count = 0
        for key, value in defaults.items():
            if cm.update_setting("attendance", key, value):
                updated_count += 1
        
        logger.info(f"Réinitialisation {updated_count} paramètres attendance aux valeurs par défaut")
        
        return {
            "status": "success",
            "message": f"Réinitialisé avec succès ({updated_count} paramètres)",
            "defaults_applied": defaults
        }
        
    except Exception as e:
        logger.error(f"Erreur réinitialisation paramètres: {e}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")
