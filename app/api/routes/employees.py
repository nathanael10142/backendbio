from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import date, datetime, timedelta

# Imports de ton projet
from app.database import get_production_db, get_presence_db
from app.models.production import Agent, Attendance
from app.models.presence import Employee, Admin
from app.api.auth import get_current_admin
from app.services.employee_mapping import mapping_service
from pydantic import BaseModel

# ✅ CORRECTION: redirect_slashes=False empêche la redirection 307 qui bloquait le front
router = APIRouter(prefix="/employees", tags=["employees"], redirect_slashes=False)

# --- SCHÉMAS DE RÉPONSE (PYDANTIC) ---

class EmployeeInfo(BaseModel):
    id: str
    name: str
    matricule: str
    department: Optional[str] = None
    position: str
    email: str
    biometric_id: Optional[str] = None
    is_active: bool
    status: str = "actif"

class EmployeeMappingStats(BaseModel):
    total_employees_with_biometric: int
    total_active_agents: int
    test_mappings: int
    successful_mappings: int
    success_rate: float
    cache_size: int

# --- ROUTES ---

# ✅ CORRECTION: Utilisation de "" au lieu de "/" pour éviter le slash final problématique
@router.get("", response_model=List[EmployeeInfo])
async def get_employees(
    current_admin: Admin = Depends(get_current_admin),
    presence_db: Session = Depends(get_presence_db),
    production_db: Session = Depends(get_production_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    department_filter: Optional[str] = Query(None, alias="department")
):
    """Récupère les employés AVEC OPTIMISATION N+1 - PLUS DE CHARGEMENT INFINI !"""
    
    # 1. Requête SQL sur colonnes réelles (is_active est un Integer en DB)
    query = presence_db.query(Employee).filter(Employee.is_active == 1)
    
    # 2. Filtres de recherche (Obligatoire d'utiliser les colonnes physiques)
    if search:
        query = query.filter(
            or_(
                Employee.nom.contains(search),
                Employee.prenom.contains(search),
                Employee.postnom.contains(search),
                Employee.matricule.contains(search),
                Employee.email.contains(search)
            )
        )
    
    if department_filter:
        query = query.filter(Employee.affectationId == department_filter)
    
    employees = query.offset(skip).limit(limit).all()
    
    # 🔥 OPTIMISATION CRITIQUE : Éviter le problème N+1
    # Collecter tous les biometric_ids des employés
    biometric_ids = [emp.biometric_id for emp in employees if emp.biometric_id]
    
    # Requête UNIQUE pour tous les agents concernés (plus de 50 requêtes individuelles !)
    agents_dict = {}
    if biometric_ids:
        # Requête directe optimisée par matricules
        agents = production_db.query(Agent).filter(
            Agent.matricule.in_(biometric_ids)
        ).all()
        
        # Créer un dictionnaire pour accès rapide
        agents_dict = {agent.matricule: agent for agent in agents}
    
    result = []
    for employee in employees:
        agent_uuid = None
        agent_status = "non_mappé"
        
        # 3. Mapping optimisé via le dictionnaire (0 requête !)
        if employee.biometric_id and employee.biometric_id in agents_dict:
            agent = agents_dict[employee.biometric_id]
            agent_uuid = agent.id
            agent_status = agent.statut or "actif"
        
        # 4. Construction via les @property du modèle (name, department, etc.)
        result.append(EmployeeInfo(
            id=agent_uuid or str(employee.id),
            name=employee.name,
            matricule=employee.matricule,
            department=employee.department, 
            position=employee.position,
            email=employee.email or "sans-email@unigom.ac.cd",
            biometric_id=employee.biometric_id,
            is_active=employee.is_active_bool,
            status=agent_status
        ))
    
    return result

@router.get("/mapping-stats", response_model=EmployeeMappingStats)
async def get_mapping_stats(
    current_admin: Admin = Depends(get_current_admin),
    presence_db: Session = Depends(get_presence_db),
    production_db: Session = Depends(get_production_db)
):
    """Statistiques de mapping entre Presence et Production"""
    stats = mapping_service.get_mapping_stats(presence_db, production_db)
    # On s'assure que les clés correspondent au schéma Pydantic
    return EmployeeMappingStats(**stats)

@router.get("/{employee_id}/attendance")
async def get_employee_attendance(
    employee_id: str,
    current_admin: Admin = Depends(get_current_admin),
    production_db: Session = Depends(get_production_db),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None)
):
    """Historique de présence pour un agent (Base Production)"""
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    attendances = production_db.query(Attendance).filter(
        Attendance.agent_uuid == employee_id,
        Attendance.date >= start_date,
        Attendance.date <= end_date
    ).order_by(Attendance.date.desc()).all()
    
    return [
        {
            "id": att.id,
            "date": att.date.isoformat(),
            "time_in": att.time_in.isoformat() if att.time_in else None,
            "time_out": att.time_out.isoformat() if att.time_out else None,
            "status": att.status
        }
        for att in attendances
    ]