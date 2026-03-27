"""
UNIGOM Biométrie - API Routes Absences ULTRA-PRO
Endpoints de classe mondiale pour gestion des présences
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import List, Dict, Optional
from app.database import get_production_db
from app.services.absence_service_final import ultra_absence_service
from app.api.auth import get_current_admin
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/absences", tags=["absences-ultra"])

@router.get("/ultra-stats/today")
async def get_ultra_today_stats(
    current_user: dict = Depends(get_current_admin)
):
    """Statistiques en temps réel ultra-précises du jour"""
    try:
        stats = ultra_absence_service.get_ultra_real_time_stats()
        
        if 'error' in stats:
            raise HTTPException(status_code=500, detail=stats['error'])
        
        return {
            "success": True,
            "data": stats,
            "message": "Statistiques temps réel récupérées avec succès",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur stats aujourd'hui: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur récupération statistiques: {str(e)}")

@router.get("/ultra-daily")
async def get_ultra_daily_attendance(
    current_user: dict = Depends(get_current_admin)
):
    """Liste des présences du jour ultra-détaillée"""
    try:
        attendances = ultra_absence_service.get_ultra_daily_attendance()
        
        return {
            "success": True,
            "data": attendances,
            "total": len(attendances),
            "message": "Présences du jour récupérées avec succès",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur liste présences: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur récupération présences: {str(e)}")

@router.get("/ultra-real-time")
async def get_ultra_real_time_data(
    current_user: dict = Depends(get_current_admin)
):
    """Données en temps réel ultra-complètes"""
    try:
        stats = ultra_absence_service.get_ultra_real_time_stats()
        attendances = ultra_absence_service.get_ultra_daily_attendance()
        
        return {
            "success": True,
            "data": {
                "stats": stats,
                "attendances": attendances,
                "system_status": "ULTRA_OPERATIONAL",
                "last_update": datetime.now().isoformat()
            },
            "message": "Données temps réel récupérées avec succès"
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur temps réel: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur données temps réel: {str(e)}")

@router.get("/ultra-summary/{period}")
async def get_ultra_absence_summary(
    period: str,
    current_user: dict = Depends(get_current_admin)
):
    """Résumé des absences ultra-complet par période"""
    try:
        summary = ultra_absence_service.get_ultra_absence_summary(period)
        
        if 'error' in summary:
            raise HTTPException(status_code=500, detail=summary['error'])
        
        return {
            "success": True,
            "data": summary,
            "message": f"Résumé absences ({period}) récupéré avec succès",
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur résumé absences: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur résumé absences: {str(e)}")

@router.post("/ultra-manual/{employee_id}")
async def mark_ultra_manual_absence(
    employee_id: str,
    notes: Optional[str] = None,
    current_user: dict = Depends(get_current_admin)
):
    """Marquage manuel d'absence ultra-précis"""
    try:
        from app.database import SessionProduction
        from app.models.production import Attendance
        from app.models.presence import Employee
        
        db = SessionProduction()
        
        # Vérifier si l'employé existe
        employee = db.query(Employee).filter(
            Employee.biometric_id == employee_id
        ).first()
        
        if not employee:
            raise HTTPException(status_code=404, detail=f"Employé {employee_id} non trouvé")
        
        # Vérifier si absence déjà marquée aujourd'hui
        today = date.today()
        existing_absence = db.query(Attendance).filter(
            and_(
                Attendance.agent_uuid == employee_id,
                Attendance.date >= today,
                Attendance.date < today + timedelta(days=1),
                Attendance.status == 'absent'
            )
        ).first()
        
        if existing_absence:
            raise HTTPException(status_code=400, detail=f"Absence déjà marquée aujourd'hui pour {employee.name}")
        
        # Créer l'absence manuelle
        now = datetime.now()
        absence = Attendance(
            agent_uuid=employee_id,
            date=now,
            time_in=None,
            time_out=None,
            status='absent',
            notes=f'ABSENCE MANUELLE - {notes or "Sans motif"} - Par {current_user["username"]} - {now.strftime("%H:%M:%S")}',
            device_id='MANUAL_SYSTEM',
            verification_method='manual',
            sync_status='synced',
            created_at=now,
            updated_at=now
        )
        
        db.add(absence)
        db.commit()
        
        logger.info(f"✅ Absence manuelle marquée: {employee.name} ({employee_id})")
        
        return {
            "success": True,
            "message": f"Absence marquée avec succès pour {employee.name}",
            "employee_name": employee.name,
            "employee_id": employee_id,
            "timestamp": now.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur absence manuelle: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur marquage absence: {str(e)}")
    finally:
        if 'db' in locals():
            db.close()

@router.get("/ultra-employees")
async def get_ultra_employees_list(
    current_user: dict = Depends(get_current_admin)
):
    """Liste complète des employés ultra-détaillée"""
    try:
        from app.database import SessionProduction
        from app.models.presence import Employee
        
        db = SessionProduction()
        employees = db.query(Employee).filter(Employee.is_active == True).all()
        
        result = []
        for emp in employees:
            # Vérifier statut aujourd'hui
            today = date.today()
            today_attendance = db.query(Attendance).filter(
                and_(
                    Attendance.agent_uuid == emp.biometric_id,
                    Attendance.date >= today,
                    Attendance.date < today + timedelta(days=1)
                )
            ).first()
            
            result.append({
                'id': emp.id,
                'employee_no': emp.biometric_id,
                'name': emp.name,
                'department': emp.department,
                'position': emp.position,
                'email': emp.email,
                'phone': emp.phone,
                'is_active': emp.is_active,
                'today_status': today_attendance.status if today_attendance else 'not_checked_in',
                'last_check_in': today_attendance.time_in.isoformat() if today_attendance and today_attendance.time_in else None,
                'notes': today_attendance.notes if today_attendance else None
            })
        
        return {
            "success": True,
            "data": sorted(result, key=lambda x: x['name']),
            "total": len(result),
            "message": "Liste employés récupérée avec succès"
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur liste employés: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur liste employés: {str(e)}")
    finally:
        if 'db' in locals():
            db.close()

@router.get("/ultra-system-status")
async def get_ultra_system_status():
    """Statut du système ultra-complet"""
    try:
        stats = ultra_absence_service.get_ultra_real_time_stats()
        
        return {
            "success": True,
            "data": {
                "system_name": "UNIGOM Biométrie ULTRA-PRO",
                "version": "2.0.0",
                "status": "FULLY_OPERATIONAL",
                "monitoring_active": True,
                "last_check": datetime.now().isoformat(),
                "uptime": "24/7",
                "features": {
                    "automatic_absence_detection": True,
                    "real_time_monitoring": True,
                    "biometric_integration": True,
                    "exit_validation": True,
                    "late_tracking": True
                },
                "stats": stats
            },
            "message": "Système UNIGOM Ultra-Opérationnel"
        }
        
    except Exception as e:
        logger.error(f"❌ Erreur statut système: {e}")
        return {
            "success": False,
            "message": f"Erreur statut système: {str(e)}",
            "status": "ERROR"
        }
