"""
UNIGOM Biométrie - API Routes pour les Absences
Gestion des absences automatiques et consultation en temps réel
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta
from typing import List, Optional
from app.database import get_production_db, get_presence_db
from app.services.absence_service import absence_service
from app.api.auth import get_current_admin
from app.models.presence import Admin, Employee

router = APIRouter(prefix="/absences", tags=["absences"])

@router.get("/stats/today")
async def get_today_absence_stats(
    current_user = Depends(get_current_admin)
):
    """
    Statistiques des absences en temps réel pour aujourd'hui
    """
    try:
        stats = absence_service.get_real_time_absence_stats()
        return {
            "success": True,
            "data": stats,
            "message": "Statistiques des absences récupérées avec succès"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur récupération stats: {str(e)}")

@router.get("/daily")
async def get_daily_absences(
    target_date: Optional[str] = Query(None, description="Date au format YYYY-MM-DD"),
    current_user = Depends(get_current_admin)
):
    """
    Liste des absences pour une date donnée
    """
    try:
        # Convertir la date si fournie
        parsed_date = None
        if target_date:
            try:
                parsed_date = datetime.strptime(target_date, "%Y-%m-%d").date()
            except ValueError:
                raise HTTPException(status_code=400, detail="Format de date invalide. Utilisez YYYY-MM-DD")
        
        absences = absence_service.get_daily_absences(parsed_date)
        
        date_str = parsed_date.isoformat() if parsed_date else date.today().isoformat()
        label = parsed_date or "aujourd'hui"
        
        return {
            "success": True,
            "data": absences,
            "count": len(absences),
            "date": date_str,
            "message": f"Liste des absences pour {label}"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur récupération absences: {str(e)}")

@router.get("/real-time")
async def get_real_time_absences(
    current_user = Depends(get_current_admin)
):
    """
    Endpoint pour le suivi en temps réel des absences
    WebSocket ou polling pour les applications frontend
    """
    try:
        # Statistiques actuelles
        stats = absence_service.get_real_time_absence_stats()
        
        # Absences du jour
        today_absences = absence_service.get_daily_absences()
        
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "stats": stats,
            "absences": today_absences,
            "message": "Données en temps réel des absences"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur données temps réel: {str(e)}")

@router.post("/manual/{employee_id}")
async def mark_manual_absence(
    employee_id: str,
    current_user = Depends(get_current_admin),
    presence_db: Session = Depends(get_presence_db)
):
    """
    Marquer manuellement une absence (pour validation manuelle)
    """
    try:
        from app.models.production import Attendance
        from datetime import date
        
        # Vérifier si l'employé existe
        employee = presence_db.query(Employee).filter(Employee.biometric_id == employee_id).first()
        if not employee:
            raise HTTPException(status_code=404, detail=f"Employé {employee_id} non trouvé")
        
        # Vérifier si une absence existe déjà pour aujourd'hui
        today = date.today()
        existing_attendance = presence_db.query(Attendance).filter(
            Attendance.agent_uuid == employee_id,
            Attendance.date == today
        ).first()
        
        if existing_attendance:
            # Mettre à jour l'enregistrement existant
            existing_attendance.status = "absent"
            existing_attendance.notes = f"Absence marquée manuellement par {current_user.username}"
            presence_db.commit()
            message = f"Absence mise à jour pour l'employé {employee_id}"
        else:
            # Créer un nouvel enregistrement d'absence
            new_attendance = Attendance(
                agent_uuid=employee_id,
                date=today,
                status="absent",
                notes=f"Absence marquée manuellement par {current_user.username}",
                device_id="MANUAL",
                created_at=datetime.now()
            )
            presence_db.add(new_attendance)
            presence_db.commit()
            message = f"Absence marquée manuellement pour l'employé {employee_id}"
        
        return {
            "success": True,
            "message": message,
            "employee_id": employee_id,
            "employee_name": employee.name,
            "marked_by": current_user.username,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur marquage absence: {str(e)}")

@router.get("/summary/{period}")
async def get_absence_summary(
    period: str,  # today, week, month
    current_user = Depends(get_current_admin),
    presence_db: Session = Depends(get_presence_db)
):
    """
    Résumé des absences pour une période donnée
    """
    try:
        from app.models.production import Attendance
        from sqlalchemy import func, date as sql_date
        
        today_date = date.today()
        
        if period == "today":
            target_date = today_date
            absences = presence_db.query(Attendance).filter(
                func.date(Attendance.date) == target_date,
                Attendance.status == 'absent'
            ).all()
            
        elif period == "week":
            # Calculer le début de la semaine (lundi)
            week_start = today_date - timedelta(days=today_date.weekday())
            absences = presence_db.query(Attendance).filter(
                func.date(Attendance.date) >= week_start,
                func.date(Attendance.date) <= today_date,
                Attendance.status == 'absent'
            ).all()
            
        elif period == "month":
            # Calculer le début du mois
            month_start = today_date.replace(day=1)
            absences = presence_db.query(Attendance).filter(
                func.date(Attendance.date) >= month_start,
                func.date(Attendance.date) <= today_date,
                Attendance.status == 'absent'
            ).all()
            
        else:
            raise HTTPException(status_code=400, detail="Période invalide. Utilisez: today, week, month")
        
        # Enrichir avec les noms des employés
        absences_data = []
        for absence in absences:
            employee = presence_db.query(Employee).filter(Employee.biometric_id == absence.agent_uuid).first()
            absences_data.append({
                "id": absence.id,
                "employee_id": absence.agent_uuid,
                "employee_name": employee.name if employee else "Inconnu",
                "date": absence.date.isoformat(),
                "reason": absence.notes or "Non spécifié",
                "marked_manually": "manuellement" in (absence.notes or "").lower()
            })
        
        return {
            "success": True,
            "period": period,
            "date_range": {
                "start": (today_date - timedelta(days=today_date.weekday())).isoformat() if period == "week" else today_date.replace(day=1).isoformat() if period == "month" else today_date.isoformat(),
                "end": today_date.isoformat()
            },
            "total_absences": len(absences_data),
            "absences": absences_data,
            "message": f"Résumé des absences pour la période: {period}"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur résumé absences: {str(e)}")
