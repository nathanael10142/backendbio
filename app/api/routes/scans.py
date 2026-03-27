from datetime import datetime, date
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from app.database import get_production_db, get_presence_db
from app.models.production import Attendance, RejectedLog
from app.models.presence import Employee
from app.api.auth import get_current_admin
from app.models.presence import Admin
from pydantic import BaseModel

router = APIRouter(prefix="/scans", tags=["scans"])

class ScanRecord(BaseModel):
    id: int | None = None
    agent_uuid: str
    agent_name: str
    agent_matricule: str
    department: str
    timestamp: datetime
    event_type: str
    status: str
    device_id: str
    raw_data: str | None = None
    rejection_reason: str | None = None
    notes: str | None = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }

class ScanStats(BaseModel):
    total_scans: int
    successful_scans: int
    rejected_scans: int
    today_scans: int
    unique_employees: int

@router.get("/all", response_model=List[ScanRecord])
async def get_all_scans(
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=10000),
    date_from: date = Query(None, description="Date de début (YYYY-MM-DD)"),
    date_to: date = Query(None, description="Date de fin (YYYY-MM-DD)"),
    employee_id: str = Query(None, description="ID employé spécifique"),
    status_filter: str = Query(None, description="Filtrer par statut: present, late, absent, rejected"),
    event_type: str = Query(None, description="Filtrer par type: check_in, check_out")
):
    """Récupérer TOUS les scans (acceptés et rejetés) avec tous les détails"""
    
    try:
        # Construire la requête de base
        query_filters = []
        
        # Filtre par date
        if date_from:
            query_filters.append(func.date(Attendance.date) >= date_from)
        if date_to:
            query_filters.append(func.date(Attendance.date) <= date_to)
        
        # Filtre par employé
        if employee_id:
            query_filters.append(Attendance.agent_uuid == employee_id)
        
        # Filtre par statut
        if status_filter:
            if status_filter == "rejected":
                # Pour les rejetés, on utilise RejectedLog
                rejected_query = prod_db.query(
                    RejectedLog.id,
                    RejectedLog.employee_no,
                    RejectedLog.timestamp,
                    RejectedLog.event_type,
                    RejectedLog.rejection_reason,
                    RejectedLog.raw_data
                )
                
                if date_from:
                    rejected_query = rejected_query.filter(func.date(RejectedLog.timestamp) >= date_from)
                if date_to:
                    rejected_query = rejected_query.filter(func.date(RejectedLog.timestamp) <= date_to)
                if employee_id:
                    rejected_query = rejected_query.filter(RejectedLog.employee_no == employee_id)
                if event_type:
                    rejected_query = rejected_query.filter(RejectedLog.event_type == event_type)
                
                rejected_records = rejected_query.order_by(desc(RejectedLog.timestamp)).offset(skip).limit(limit).all()
                
                # Convertir en ScanRecord
                result = []
                for record in rejected_records:
                    # Récupérer les infos de l'agent avec gestion d'erreur
                    agent_name = f"Inconnu-{record.employee_no}"
                    department = f"Non spécifié-{record.employee_no}"
                    
                    try:
                        # Utiliser la table rhunigom__database_production.employees
                        agent_query = prod_db.execute(
                            "SELECT nom, postnom, prenom FROM rhunigom__database_production.employees WHERE matricule = ?",
                            (record.employee_no,)
                        )
                        agent_result = agent_query.fetchone()
                        if agent_result:
                            nom, postnom, prenom = agent_result
                            agent_name = f"{nom} {postnom or ''} {prenom or ''}".strip()
                    except Exception as e:
                        print(f"Erreur lors de la récupération de l'agent rejeté {record.employee_no}: {e}")
                    
                    try:
                        employee = presence_db.query(Employee).filter(Employee.biometric_id == record.employee_no).first()
                        if employee:
                            department = employee.department
                    except Exception as e:
                        print(f"Erreur lors de la récupération de l'employé presence rejeté {record.employee_no}: {e}")
                    
                    result.append(ScanRecord(
                        id=record.id,
                        agent_uuid=record.employee_no,
                        agent_name=agent_name,
                        agent_matricule=record.employee_no,
                        department=department,
                        timestamp=record.timestamp,
                        event_type=record.event_type,
                        status="rejected",
                        device_id="HIK001",
                        raw_data=record.raw_data,
                        rejection_reason=record.rejection_reason,
                        notes=f"Rejeté: {record.rejection_reason}"
                    ))
                
                return result
            else:
                query_filters.append(Attendance.status == status_filter)
        
        # Filtre par type d'événement
        if event_type:
            # Pour les attendances, on déduit le type à partir de time_in/time_out
            if event_type == "check_in":
                query_filters.append(Attendance.time_in.isnot(None))
            elif event_type == "check_out":
                query_filters.append(Attendance.time_out.isnot(None))
        
        # Requête pour les pointages acceptés
        attendance_query = prod_db.query(
            Attendance.id,
            Attendance.agent_uuid,
            Attendance.date,
            Attendance.time_in,
            Attendance.time_out,
            Attendance.status,
            Attendance.notes
        )
        
        # Appliquer les filtres
        if query_filters:
            attendance_query = attendance_query.filter(and_(*query_filters))
        
        attendance_records = attendance_query.order_by(desc(Attendance.date)).offset(skip).limit(limit).all()
        
        # Convertir en ScanRecord
        result = []
        for record in attendance_records:
            # Récupérer les infos de l'agent avec gestion d'erreur
            agent_name = f"Inconnu-{record.agent_uuid}"
            department = f"Non spécifié-{record.agent_uuid}"
            
            try:
                # Utiliser la table rhunigom__database_production.employees
                agent_query = prod_db.execute(
                    "SELECT nom, postnom, prenom FROM rhunigom__database_production.employees WHERE matricule = ?",
                    (record.agent_uuid,)
                )
                agent_result = agent_query.fetchone()
                if agent_result:
                    nom, postnom, prenom = agent_result
                    agent_name = f"{nom} {postnom or ''} {prenom or ''}".strip()
            except Exception as e:
                print(f"Erreur lors de la récupération de l'agent {record.agent_uuid}: {e}")
            
            try:
                employee = presence_db.query(Employee).filter(Employee.biometric_id == record.agent_uuid).first()
                if employee:
                    department = employee.department
            except Exception as e:
                print(f"Erreur lors de la récupération de l'employé presence {record.agent_uuid}: {e}")
            
            # Déterminer le type d'événement
            event_type_scan = "check_in" if record.time_in and not record.time_out else "check_out" if record.time_out else "check_in"
            
            # Utiliser time_in ou time_out pour le timestamp
            timestamp = record.time_out if record.time_out else record.time_in
            
            result.append(ScanRecord(
                id=record.id,
                agent_uuid=record.agent_uuid,
                agent_name=agent_name,
                agent_matricule=record.agent_uuid,
                department=department,
                timestamp=timestamp,
                event_type=event_type_scan,
                status=record.status,
                device_id="HIK001",
                raw_data=None,
                rejection_reason=None,
                notes=record.notes
            ))
        
        return result
    except Exception as e:
        print(f"Erreur générale dans get_all_scans: {e}")
        # Retourner une liste vide en cas d'erreur
        return []

@router.get("/stats", response_model=ScanStats)
async def get_scan_stats(
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db)
):
    """Statistiques sur tous les scans"""
    
    today = date.today()
    
    # Total des pointages acceptés
    total_attendances = prod_db.query(func.count(Attendance.id)).scalar() or 0
    
    # Total des rejetés
    total_rejected = prod_db.query(func.count(RejectedLog.id)).scalar() or 0
    
    # Scans d'aujourd'hui
    today_attendances = prod_db.query(func.count(Attendance.id)).filter(
        func.date(Attendance.date) == today
    ).scalar() or 0
    
    today_rejected = prod_db.query(func.count(RejectedLog.id)).filter(
        func.date(RejectedLog.timestamp) == today
    ).scalar() or 0
    
    # Employés uniques ayant scanné
    unique_employees = prod_db.query(func.count(func.distinct(Attendance.agent_uuid))).scalar() or 0
    
    return ScanStats(
        total_scans=total_attendances + total_rejected,
        successful_scans=total_attendances,
        rejected_scans=total_rejected,
        today_scans=today_attendances + today_rejected,
        unique_employees=unique_employees
    )

@router.get("/employees")
async def get_scan_employees(
    current_admin: Admin = Depends(get_current_admin),
    prod_db: Session = Depends(get_production_db),
    presence_db: Session = Depends(get_presence_db)
):
    """Liste de tous les employés ayant des scans"""
    
    try:
        # Récupérer tous les agents uniques des attendances
        agent_ids = prod_db.query(Attendance.agent_uuid).distinct().all()
        
        employees = []
        for (agent_id,) in agent_ids:
            agent_name = f"Inconnu-{agent_id}"
            department = f"Non spécifié-{agent_id}"
            
            # Essayer de récupérer les infos de l'agent avec gestion d'erreur
            try:
                # Utiliser la table rhunigom__database_production.employees au lieu de agents
                agent_query = prod_db.execute(
                    "SELECT nom, postnom, prenom FROM rhunigom__database_production.employees WHERE matricule = ?",
                    (agent_id,)
                )
                agent_result = agent_query.fetchone()
                if agent_result:
                    nom, postnom, prenom = agent_result
                    agent_name = f"{nom} {postnom or ''} {prenom or ''}".strip()
            except Exception as e:
                print(f"Erreur lors de la récupération de l'agent {agent_id}: {e}")
            
            # Essayer de récupérer les infos de l'employé presence
            try:
                employee = presence_db.query(Employee).filter(Employee.biometric_id == agent_id).first()
                if employee:
                    department = employee.department
            except Exception as e:
                print(f"Erreur lors de la récupération de l'employé presence {agent_id}: {e}")
            
            employees.append({
                "agent_uuid": agent_id,
                "agent_name": agent_name,
                "department": department
            })
        
        return employees
    except Exception as e:
        print(f"Erreur générale dans get_scan_employees: {e}")
        # Retourner une liste vide en cas d'erreur
        return []
