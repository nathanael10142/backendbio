from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc, text
from datetime import datetime, date, timedelta
from typing import List, Optional
import io

from app.database import get_production_db, get_presence_db
from app.models.presence import Admin, Employee as PresenceEmployee
from app.models.production import Employee as ProductionEmployee, Attendance, RejectedLog
from app.api.auth import get_current_admin
from app.services.employee_mapping import mapping_service
from app.services.pdf_generator import pdf_generator
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/reports", tags=["reports"])

# --- MODÈLES PYDANTIC ---

class DailyReportRequest(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    department: Optional[str] = None

class AttendanceRecord(BaseModel):
    id: int
    agent_uuid: str
    agent_name: str
    date: str
    time_in: Optional[str] = None
    time_out: Optional[str] = None
    status: str
    department: Optional[str] = None
    device_id: Optional[str] = None

class NoAttendanceResponse(BaseModel):
    success: bool
    message: str
    date: str
    total_no_attendance: int
    employees: List[dict]

class RetardsResponse(BaseModel):
    success: bool
    message: str
    period: dict
    total_retards: int
    retards: List[dict]

class AbsencesResponse(BaseModel):
    success: bool
    message: str
    period: dict
    total_absences: int
    absences: List[dict]

class StatisticsResponse(BaseModel):
    success: bool
    message: str
    period: dict
    total_employees: int
    attendance_stats: dict
    department_stats: List[dict]

class DailyReportResponse(BaseModel):
    success: bool
    message: str
    total_records: int
    date_range: dict
    records: List[AttendanceRecord]

# --- FONCTIONS UTILITAIRES ---

def format_biometric_id(val):
    """Formate le biometric_id avec 8 chiffres (ex: 1 -> 00000001)"""
    if not val:
        return ""
    # Si déjà formaté avec 8 chiffres, le retourner tel quel
    str_val = str(val).strip()
    if len(str_val) == 8 and str_val.isdigit():
        return str_val
    # Sinon, formater avec 8 chiffres
    return str_val.zfill(8)

def clean_id(val):
    """Préserve le format complet du biometric_id (avec zéros non significatifs)"""
    return str(val).strip() if val else ""

# --- ROUTES ---

@router.post("/database-first/daily", response_model=DailyReportResponse)
async def get_daily_report_database_first(
    report_request: DailyReportRequest,
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db)
):
    """Générer un rapport quotidien - Database-First"""
    try:
        logger.info(f"Début génération rapport quotidien avec paramètres: {report_request}")
        
        # Paramètres par défaut
        today = date.today()
        start_date = report_request.start_date or today.isoformat()
        end_date = report_request.end_date or today.isoformat()
        
        logger.info(f"Dates traitées: start_date={start_date}, end_date={end_date}")
        
        # Convertir en objets date
        try:
            start_dt = datetime.fromisoformat(start_date).date()
            end_dt = datetime.fromisoformat(end_date).date()
            logger.info("Conversion fromisoformat réussie")
        except ValueError as e:
            logger.warning(f"fromisoformat a échoué: {e}")
            # Essayer d'autres formats de date courants
            try:
                start_dt = datetime.strptime(start_date, '%Y-%m-%d').date()
                end_dt = datetime.strptime(end_date, '%Y-%m-%d').date()
                logger.info("Conversion strptime réussie")
            except ValueError as e2:
                logger.error(f"Toutes les conversions de date ont échoué: {e2}")
                raise HTTPException(status_code=400, detail="Format de date invalide. Utilisez YYYY-MM-DD")
        
        # Récupérer les employés actifs
        logger.info("Récupération des employés actifs...")
        employees = prod_db.query(ProductionEmployee).filter(ProductionEmployee.is_active == 1).all()
        logger.info(f"Trouvé {len(employees)} employés actifs")
        
        # Utiliser le champ 'id' au lieu de 'biometric_id' pour le modèle Employee
        name_map = {clean_id(e.id): e.name for e in employees if e.id}
        dept_map = {clean_id(e.id): e.department for e in employees if e.id}
        
        # Récupérer les enregistrements de présence
        logger.info("Récupération des enregistrements de présence...")
        attendances = presence_db.query(Attendance).filter(
            func.date(Attendance.date) >= start_dt,
            func.date(Attendance.date) <= end_dt
        ).order_by(desc(Attendance.date)).all()
        logger.info(f"Trouvé {len(attendances)} enregistrements de présence")
        
        # Filtrer par département si spécifié
        if report_request.department:
            attendances = [
                att for att in attendances 
                if dept_map.get(clean_id(att.agent_uuid), "") == report_request.department
            ]
        
        # Construire la réponse
        logger.info("Construction de la réponse...")
        records = []
        for att in attendances:
            try:
                c_id = clean_id(att.agent_uuid)
                record = AttendanceRecord(
                    id=att.id,
                    agent_uuid=format_biometric_id(att.agent_uuid),  # Formatage 8 chiffres
                    agent_name=name_map.get(clean_id(att.agent_uuid), f"Inconnu ({format_biometric_id(att.agent_uuid)})"),
                    employee_name=name_map.get(clean_id(att.agent_uuid), f"Inconnu ({format_biometric_id(att.agent_uuid)})"),
                    employee_department=dept_map.get(clean_id(att.agent_uuid), "N/A"),
                    date=att.date.isoformat() if hasattr(att.date, 'isoformat') else str(att.date),
                    time_in=att.time_in,
                    time_out=att.time_out,
                    status=att.status,
                    department=dept_map.get(clean_id(att.agent_uuid), "N/A"),
                    device_id=getattr(att, 'device_id', None)
                )
                records.append(record)
            except Exception as e:
                logger.error(f"Erreur traitement enregistrement {att.id}: {e}")
                continue
        
        logger.info(f"Réponse construite avec {len(records)} enregistrements")
        
        return DailyReportResponse(
            success=True,
            message=f"Rapport généré avec succès ({len(records)} enregistrements)",
            total_records=len(records),
            date_range={
                "start_date": start_date,
                "end_date": end_date
            },
            records=records
        )
        
    except Exception as e:
        logger.error(f"Erreur génération rapport quotidien: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération du rapport: {str(e)}")

@router.post("/database-first/mark-absences")
async def manual_mark_absences(
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db)
):
    """Marquer manuellement les absences - Database-First"""
    try:
        from datetime import date
        from app.models.production import Attendance
        
        today = date.today()
        
        # Récupérer tous les employés actifs
        all_employees = prod_db.query(ProductionEmployee).filter(ProductionEmployee.is_active == 1).all()
        
        marked_count = 0
        for emp in all_employees:
            # Vérifier si l'employé a déjà un enregistrement aujourd'hui
            existing = presence_db.query(Attendance).filter(
                Attendance.agent_uuid == str(emp.id),
                Attendance.date == today
            ).first()
            
            if not existing:
                # Marquer comme absent
                attendance = Attendance(
                    agent_uuid=str(emp.id),
                    date=today,
                    status="absent",
                    timezone="Africa/Lubumbashi"
                    # created_at et updated_at sont gérés automatiquement
                )
                presence_db.add(attendance)
                marked_count += 1
                logger.info(f"Absence marquée pour {emp.name} ({emp.department})")
        
        presence_db.commit()
        
        return {
            "success": True,
            "message": f"Marquage des absences exécuté avec succès - {marked_count} absences marquées",
            "marked_count": marked_count,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Erreur marquage manuel des absences: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors du marquage manuel des absences: {str(e)}")

@router.post("/database-first/cleanup-test-data")
async def cleanup_test_data(
    current_admin: Admin = Depends(get_current_admin),
    presence_db: Session = Depends(get_presence_db)
):
    """Nettoyer les données de test de la table attendances - Database-First"""
    try:
        from app.models.production import Attendance
        
        # Supprimer les enregistrements de test (test-agent-*)
        deleted_count = presence_db.query(Attendance).filter(
            Attendance.agent_uuid.like('test-agent-%')
        ).delete()
        
        presence_db.commit()
        
        # Compter les enregistrements restants
        remaining_count = presence_db.query(Attendance).count()
        
        return {
            "success": True,
            "message": f"Nettoyage des données de test effectué - {deleted_count} enregistrements supprimés",
            "deleted_count": deleted_count,
            "remaining_count": remaining_count,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Erreur nettoyage données de test: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors du nettoyage des données de test: {str(e)}")

@router.post("/database-first/no-attendance", response_model=NoAttendanceResponse)
async def get_no_attendance_database_first(
    report_request: DailyReportRequest,
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db)
):
    """Générer un rapport des employés sans pointage - Database-First"""
    try:
        # Paramètres par défaut
        today = date.today()
        target_date = report_request.start_date or today.isoformat()
        target_dt = datetime.fromisoformat(target_date).date()
        
        # Récupérer tous les employés actifs
        all_employees = prod_db.query(ProductionEmployee).filter(ProductionEmployee.is_active == 1).all()
        
        # Récupérer les employés qui ont pointé aujourd'hui
        attended_employees = presence_db.query(Attendance.agent_uuid).filter(
            func.date(Attendance.date) == target_dt
        ).distinct().all()
        
        # Créer un set des UUIDs qui ont pointé
        attended_uuids = set(att[0] for att in attended_employees)
        
        # Filtrer les employés qui n'ont pas pointé
        no_attendance_employees = []
        for emp in all_employees:
            emp_uuid = str(emp.id) if emp.id else None
            
            # Filtrer par département si spécifié
            if report_request.department and emp.department != report_request.department:
                continue
                
            # Vérifier si l'employé n'a pas pointé
            if emp_uuid and emp_uuid not in attended_uuids:
                employee_data = {
                    "id": emp.id,
                    "agent_uuid": format_biometric_id(emp_uuid),  # Formatage 8 chiffres
                    "agent_name": emp.name,
                    "department": emp.department,
                    "position": emp.position,
                    "email": emp.email,
                    "phone": emp.phone,
                    "status": "no_attendance",
                    "reason": "Aucun pointage enregistré"
                }
                no_attendance_employees.append(employee_data)
        
        return NoAttendanceResponse(
            success=True,
            message=f"Rapport des employés sans pointage généré avec succès ({len(no_attendance_employees)} employés)",
            date=target_date,
            total_no_attendance=len(no_attendance_employees),
            employees=no_attendance_employees
        )
        
    except Exception as e:
        logger.error(f"Erreur génération rapport no-attendance: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération du rapport des employés sans pointage: {str(e)}")

@router.post("/database-first/retards", response_model=RetardsResponse)
async def get_retards_database_first(
    report_request: DailyReportRequest,
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db)
):
    """Générer un rapport des retards - Database-First"""
    try:
        # Paramètres par défaut
        today = date.today()
        start_date = report_request.start_date or today.isoformat()
        end_date = report_request.end_date or today.isoformat()
        
        # Convertir en objets date
        start_dt = datetime.fromisoformat(start_date).date()
        end_dt = datetime.fromisoformat(end_date).date()
        
        # Récupérer les employés actifs
        employees = prod_db.query(ProductionEmployee).filter(ProductionEmployee.is_active == 1).all()
        name_map = {clean_id(e.id): e.name for e in employees if e.id}
        dept_map = {clean_id(e.id): e.department for e in employees if e.id}
        
        # Récupérer les retards (status = 'late')
        retards = presence_db.query(Attendance).filter(
            func.date(Attendance.date) >= start_dt,
            func.date(Attendance.date) <= end_dt,
            Attendance.status == 'late'
        ).order_by(desc(Attendance.date)).all()
        
        # Filtrer par département si spécifié
        if report_request.department:
            retards = [
                retard for retard in retards 
                if dept_map.get(clean_id(retard.agent_uuid), "") == report_request.department
            ]
        
        # Construire la réponse
        retards_list = []
        for retard_record in retards:
            c_id = clean_id(retard_record.agent_uuid)
            retard_data = {
                "id": retard_record.id,
                "agent_uuid": format_biometric_id(retard_record.agent_uuid),  # Formatage 8 chiffres
                "agent_name": name_map.get(c_id, f"Inconnu ({format_biometric_id(retard_record.agent_uuid)})"),
                "date": retard_record.date.isoformat() if hasattr(retard_record.date, 'isoformat') else str(retard_record.date),
                "time_in": retard_record.time_in,
                "department": dept_map.get(c_id, "N/A"),
                "late_duration": retard_record.late_duration,
                "notes": retard_record.notes,
                "device_id": getattr(retard_record, 'device_id', None),
                "retard_reason": "Retard" if not retard_record.notes else retard_record.notes
            }
            retards_list.append(retard_data)
        
        return RetardsResponse(
            success=True,
            message=f"Rapport des retards généré avec succès ({len(retards_list)} retards)",
            period={
                "start_date": start_date,
                "end_date": end_date
            },
            total_retards=len(retards_list),
            retards=retards_list
        )
        
    except Exception as e:
        logger.error(f"Erreur génération rapport retards: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération du rapport des retards: {str(e)}")

@router.post("/database-first/absences", response_model=AbsencesResponse)
async def get_absences_database_first(
    report_request: DailyReportRequest,
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db)
):
    """Générer un rapport des absences - Database-First"""
    try:
        # Paramètres par défaut
        today = date.today()
        start_date = report_request.start_date or today.isoformat()
        end_date = report_request.end_date or today.isoformat()
        
        # Convertir en objets date
        start_dt = datetime.fromisoformat(start_date).date()
        end_dt = datetime.fromisoformat(end_date).date()
        
        # Récupérer les employés actifs
        employees = prod_db.query(ProductionEmployee).filter(ProductionEmployee.is_active == 1).all()
        name_map = {clean_id(e.id): e.name for e in employees if e.id}
        dept_map = {clean_id(e.id): e.department for e in employees if e.id}
        
        # Récupérer les absences (status = 'absent')
        absences = presence_db.query(Attendance).filter(
            func.date(Attendance.date) >= start_dt,
            func.date(Attendance.date) <= end_dt,
            Attendance.status == 'absent'
        ).order_by(desc(Attendance.date)).all()
        
        # Filtrer par département si spécifié
        if report_request.department:
            absences = [
                abs for abs in absences 
                if dept_map.get(clean_id(abs.agent_uuid), "") == report_request.department
            ]
        
        # Construire la réponse
        absences_list = []
        for abs_record in absences:
            c_id = clean_id(abs_record.agent_uuid)
            absence_data = {
                "id": abs_record.id,
                "agent_uuid": format_biometric_id(abs_record.agent_uuid),  # Formatage 8 chiffres
                "employee_name": name_map.get(c_id, f"Inconnu ({format_biometric_id(abs_record.agent_uuid)})"),
                "employee_biometric_id": format_biometric_id(abs_record.agent_uuid),
                "employee_department": dept_map.get(c_id, "N/A"),
                "employee_email": "",  # Pas d'email dans la table Attendance
                "absence_date": abs_record.date.isoformat() if hasattr(abs_record.date, 'isoformat') else str(abs_record.date),
                "campus": "Siège",  # Valeur par défaut
                "device_id": getattr(abs_record, 'device_id', None),
                "notes": abs_record.notes,
                "reason": "Absence non justifiée" if not abs_record.notes else abs_record.notes
            }
            absences_list.append(absence_data)
        
        return AbsencesResponse(
            success=True,
            message=f"Rapport d'absences généré avec succès ({len(absences_list)} absences)",
            period={
                "start_date": start_date,
                "end_date": end_date
            },
            total_absences=len(absences_list),
            absences=absences_list
        )
        
    except Exception as e:
        logger.error(f"Erreur génération rapport absences: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération du rapport d'absences: {str(e)}")

@router.post("/database-first/statistics", response_model=StatisticsResponse)
async def get_statistics_database_first(
    report_request: DailyReportRequest,
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db)
):
    """Générer des statistiques - Database-First"""
    try:
        # Paramètres par défaut
        today = date.today()
        start_date = report_request.start_date or today.isoformat()
        end_date = report_request.end_date or today.isoformat()
        
        # Convertir en objets date
        start_dt = datetime.fromisoformat(start_date).date()
        end_dt = datetime.fromisoformat(end_date).date()
        
        # Total employés actifs
        total_employees = prod_db.query(func.count(ProductionEmployee.id)).filter(
            ProductionEmployee.is_active == 1
        ).scalar() or 0
        
        # Statistiques de présence
        attendance_stats = presence_db.query(
            Attendance.status, 
            func.count(Attendance.id)
        ).filter(
            func.date(Attendance.date) >= start_dt,
            func.date(Attendance.date) <= end_dt
        ).group_by(Attendance.status).all()
        
        stats_map = {status: count for status, count in attendance_stats}
        
        # Statistiques par département
        dept_query = presence_db.query(
            func.count(Attendance.id)
        ).filter(
            func.date(Attendance.date) >= start_dt,
            func.date(Attendance.date) <= end_dt
        ).all()
        
        # Récupérer les départements pour le mapping
        employees = prod_db.query(ProductionEmployee).filter(ProductionEmployee.is_active == 1).all()
        dept_map = {clean_id(e.id): e.department for e in employees if e.id}
        
        # Calculer les stats par département
        attendances_for_dept = presence_db.query(Attendance).filter(
            func.date(Attendance.date) >= start_dt,
            func.date(Attendance.date) <= end_dt
        ).all()
        
        department_counts = {}
        for att in attendances_for_dept:
            dept = dept_map.get(clean_id(att.agent_uuid), "Non assigné")
            department_counts[dept] = department_counts.get(dept, 0) + 1
        
        department_stats = [
            {"department": dept, "count": count} 
            for dept, count in sorted(department_counts.items())
        ]
        
        return StatisticsResponse(
            success=True,
            message=f"Statistiques générées avec succès",
            period={
                "start_date": start_date,
                "end_date": end_date
            },
            total_employees=total_employees,
            attendance_stats={
                "present": stats_map.get('present', 0),
                "absent": stats_map.get('absent', 0),
                "late": stats_map.get('late', 0),
                "early_checkin": stats_map.get('early_checkin', 0),
                "pending_checkout": stats_map.get('pending_checkout', 0)
            },
            department_stats=department_stats
        )
        
    except Exception as e:
        logger.error(f"Erreur génération statistiques: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération des statistiques: {str(e)}")

@router.get("/database-first/departments")
async def get_departments(
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db)
):
    """Récupérer la liste des départements - Database-First"""
    try:
        departments = prod_db.query(ProductionEmployee.department).filter(
            ProductionEmployee.is_active == 1,
            ProductionEmployee.department.isnot(None)
        ).distinct().all()
        
        dept_list = [dept[0] for dept in departments if dept[0]]
        
        return {
            "success": True,
            "departments": sorted(dept_list)
        }
        
    except Exception as e:
        logger.error(f"Erreur récupération départements: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des départements: {str(e)}")

@router.post("/database-first/generate")
async def generate_ultra_professional_pdf(
    report_request: DailyReportRequest,
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db)
):
    """Générer un rapport PDF ultra-professionnel - Design exceptionnel"""
    try:
        logger.info("🎨 Génération PDF ultra-professionnel UNIGOM...")
        
        # Paramètres par défaut
        today = date.today()
        start_date = report_request.start_date or today.isoformat()
        end_date = report_request.end_date or today.isoformat()
        
        # Convertir en objets date
        try:
            start_dt = datetime.fromisoformat(start_date).date()
            end_dt = datetime.fromisoformat(end_date).date()
        except ValueError:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_dt = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Récupérer les employés actifs
        employees = prod_db.query(ProductionEmployee).filter(ProductionEmployee.is_active == 1).all()
        name_map = {clean_id(e.id): e.name for e in employees if e.id}
        dept_map = {clean_id(e.id): e.department for e in employees if e.id}
        
        # Récupérer les enregistrements de présence
        attendances = presence_db.query(Attendance).filter(
            func.date(Attendance.date) >= start_dt,
            func.date(Attendance.date) <= end_dt
        ).order_by(desc(Attendance.date)).all()
        
        # Filtrer par département si spécifié
        if report_request.department:
            attendances = [
                att for att in attendances 
                if dept_map.get(clean_id(att.agent_uuid), "") == report_request.department
            ]
        
        # Récupérer les absences (status = 'absent')
        absences = [att for att in attendances if att.status == 'absent']
        
        # Récupérer les retards (status = 'late')
        retards = [att for att in attendances if att.status == 'late']
        
        # Récupérer les employés sans pointage
        all_employee_ids = {clean_id(e.id) for e in employees}
        attendance_employee_ids = {clean_id(att.agent_uuid) for att in attendances}
        no_attendance_ids = all_employee_ids - attendance_employee_ids
        
        employees_without_attendance = []
        for emp_id in no_attendance_ids:
            employee = next((e for e in employees if clean_id(e.id) == emp_id), None)
            if employee:
                employees_without_attendance.append({
                    'id': emp_id,
                    'employee_name': employee.name,
                    'employee_department': employee.department,
                    'employee_biometric_id': format_biometric_id(employee.id),
                    'status': 'no_attendance',
                    'date': end_date,
                    'notes': 'Aucun pointage enregistré'
                })
        
        # Calculer les statistiques complètes
        stats = {
            'total_employees': len(employees),
            'present': len([a for a in attendances if a.status == 'present']),
            'absent': len(absences),
            'late': len(retards),
            'incomplete': len([a for a in attendances if a.status == 'incomplete']),
            'no_attendance': len(employees_without_attendance)
        }
        
        # Préparer les données complètes pour le PDF
        records = []
        for att in attendances:
            try:
                c_id = clean_id(att.agent_uuid)
                record_data = {
                    'id': att.id,
                    'employee_name': name_map.get(c_id, f"Inconnu ({format_biometric_id(att.agent_uuid)})"),
                    'employee_department': dept_map.get(c_id, "N/A"),
                    'date': att.date.isoformat() if hasattr(att.date, 'isoformat') else str(att.date),
                    'time_in': att.time_in,
                    'time_out': att.time_out,
                    'status': att.status,
                    'device_id': getattr(att, 'device_id', 'N/A')
                }
                records.append(record_data)
            except Exception as e:
                logger.error(f"Erreur traitement enregistrement {att.id}: {e}")
                continue
        
        # Préparer les données complètes du rapport
        report_data = {
            'start_date': start_date,
            'end_date': end_date,
            'statistics': stats,
            'records': records,
            'absences': [{
                'id': abs.id,
                'employee_name': name_map.get(clean_id(abs.agent_uuid), f"Inconnu ({format_biometric_id(abs.agent_uuid)})"),
                'employee_department': dept_map.get(clean_id(abs.agent_uuid), "N/A"),
                'employee_biometric_id': format_biometric_id(abs.agent_uuid),
                'absence_date': abs.date.isoformat() if hasattr(abs.date, 'isoformat') else str(abs.date),
                'device_id': getattr(abs, 'device_id', 'N/A'),
                'notes': abs.notes
            } for abs in absences],
            'retards': [{
                'id': ret.id,
                'employee_name': name_map.get(clean_id(ret.agent_uuid), f"Inconnu ({format_biometric_id(ret.agent_uuid)})"),
                'employee_department': dept_map.get(clean_id(ret.agent_uuid), "N/A"),
                'employee_biometric_id': format_biometric_id(ret.agent_uuid),
                'retard_date': ret.date.isoformat() if hasattr(ret.date, 'isoformat') else str(ret.date),
                'time_in': ret.time_in,
                'device_id': getattr(ret, 'device_id', 'N/A')
            } for ret in retards],
            'employees_without_attendance': employees_without_attendance,
            'total_records': len(records),
            'total_absences': len(absences),
            'total_retards': len(retards),
            'total_no_attendance': len(employees_without_attendance),
            'generated_at': datetime.now().isoformat(),
            'generated_by': current_admin.username
        }
        
        # Générer le PDF avec le design ultra-professionnel
        logger.info("📄 Génération du PDF avec design exceptionnel...")
        pdf_data = pdf_generator.generate_attendance_report_pdf(report_data)
        
        # Créer le nom de fichier professionnel
        filename = f"UNIGOM_Rapport_Presence_{start_date}_au_{end_date}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Retourner le PDF en streaming
        logger.info(f"✅ PDF généré avec succès: {filename} ({len(pdf_data)} bytes)")
        
        return StreamingResponse(
            io.BytesIO(pdf_data),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        logger.error(f"❌ Erreur génération PDF ultra-professionnel: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération du PDF: {str(e)}")

# Import des modèles nécessaires
from app.models.production import Attendance, Employee as ProductionEmployee
