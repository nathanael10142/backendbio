"""
UNIGOM Biométrie - Service de Gestion des Absences
Détection automatique des absences en temps réel
"""

import asyncio
import logging
from datetime import datetime, time, date
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.database import SessionProduction
from app.models.presence import Employee
from app.models.production import Attendance
from app.core.config import settings

class AbsenceService:
    """
    Service pour la gestion automatique des absences
    Vérifie en temps réel les employés qui n'ont pas pointé avant 08:20
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # PLUS DE HARDCODING - Tout depuis system_settings
        self.CHECK_INTERVAL = 60  # Vérifier toutes les 60 secondes
        
    async def start_absence_monitor(self):
        """
        Démarrer le moniteur d'absences en arrière-plan
        Vérifie automatiquement les absences toutes les minutes
        """
        self.logger.info("Démarrage du moniteur d'absences automatiques...")
        
        while True:
            try:
                await self.check_and_mark_absences()
                await asyncio.sleep(self.CHECK_INTERVAL)
            except Exception as e:
                self.logger.error(f"Erreur dans le moniteur d'absences: {e}")
                await asyncio.sleep(self.CHECK_INTERVAL)
    
    async def check_and_mark_absences(self):
        """
        Vérifier et marquer automatiquement les absences du jour
        """
        today = date.today()
        current_time = datetime.now().time()
        
        # PLUS DE HARDCODING - Récupérer depuis system_settings
        from app.services.config_manager import config_manager
        absence_limit_str = config_manager.get_value("attendance", "absence_limit")
        from datetime import datetime
        try:
            absence_limit = datetime.strptime(absence_limit_str, "%H:%M").time()
        except:
            raise ValueError(f"❌ absence_limit '{absence_limit_str}' invalide dans la base de données")
        
        # Ne vérifier les absences qu'après l'heure limite configurée
        if current_time < absence_limit:
            return
        
        db = SessionProduction()
        try:
            # Récupérer tous les employés actifs
            active_employees = db.query(Employee).filter(
                Employee.is_active == True
            ).all()
            
            for employee in active_employees:
                await self.process_employee_absence(employee, today, db)
                
            # Commit toutes les absences détectées
            db.commit()
            self.logger.info(f"Vérification des absences terminée pour {today}")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la vérification des absences: {e}")
            db.rollback()
        finally:
            db.close()
    
    async def process_employee_absence(self, employee: Employee, today: date, db: Session):
        """
        Traiter l'absence d'un employé pour aujourd'hui
        """
        try:
            # Vérifier si l'employé a déjà pointé aujourd'hui
            existing_attendance = db.query(Attendance).filter(
                and_(
                    Attendance.employee_id == employee.id,
                    Attendance.date == today,
                    or_(
                        Attendance.status.in_(['present', 'late', 'early_departure']),
                        Attendance.check_in_time.isnot(None)
                    )
                )
            ).first()
            
            if existing_attendance:
                # L'employé a déjà pointé, pas besoin de marquer absence
                return
            
            # Vérifier si une absence est déjà enregistrée pour aujourd'hui
            existing_absence = db.query(Attendance).filter(
                and_(
                    Attendance.employee_id == employee.id,
                    Attendance.date == today,
                    Attendance.status == 'absent'
                )
            ).first()
            
            if existing_absence:
                # Absence déjà enregistrée
                return
            
            # Marquer automatiquement l'absence
            absence_record = Attendance(
                employee_id=employee.id,
                employee_no=employee.employee_no,
                date=today,
                status='absent',
                check_in_time=None,
                check_out_time=None,
                work_duration=None,
                late_duration=None,
                notes='Absence automatique - Aucun pointage avant 08:20',
                created_at=datetime.now(),
                updated_at=datetime.now(),
                device_id='system_auto',
                verification_method='automatic',
                sync_status='synced'
            )
            
            db.add(absence_record)
            
            self.logger.warning(
                f"ABSENCE AUTOMATIQUE: {employee.name} ({employee.employee_no}) - "
                f"Aucun pointage avant 08:20 le {today}"
            )
            
            # Envoyer notification immédiate (optionnel)
            await self.send_absence_notification(employee, today)
            
        except Exception as e:
            self.logger.error(f"Erreur traitement absence pour {employee.name}: {e}")
    
    async def send_absence_notification(self, employee: Employee, absence_date: date):
        """
        Envoyer une notification d'absence immédiate
        """
        try:
            # Ici vous pouvez intégrer avec un service de notification
            # Email, SMS, WebSocket, etc.
            
            notification_data = {
                'type': 'absence_automatic',
                'employee_id': employee.id,
                'employee_name': employee.name,
                'employee_no': employee.employee_no,
                'date': absence_date.isoformat(),
                'time': '08:20',
                'reason': 'Aucun pointage avant 08:20',
                'timestamp': datetime.now().isoformat()
            }
            
            # Pour l'instant, juste logger
            self.logger.info(f"NOTIFICATION ABSENCE: {notification_data}")
            
            # TODO: Intégrer avec service de notification réel
            # await notification_service.send(notification_data)
            
        except Exception as e:
            self.logger.error(f"Erreur notification absence: {e}")
    
    def get_daily_absences(self, target_date: date = None) -> List[Dict[str, Any]]:
        """
        Récupérer la liste des absences pour une date donnée
        """
        if target_date is None:
            target_date = date.today()
            
        db = SessionProduction()
        try:
            absences = db.query(Attendance).filter(
                and_(
                    Attendance.date == target_date,
                    Attendance.status == 'absent'
                )
            ).all()
            
            return [
                {
                    'id': absence.id,
                    'employee_name': absence.employee.name if absence.employee else 'Inconnu',
                    'employee_no': absence.employee_no,
                    'date': absence.date.isoformat(),
                    'status': absence.status,
                    'notes': absence.notes,
                    'created_at': absence.created_at.isoformat() if absence.created_at else None,
                    'is_automatic': 'automatique' in (absence.notes or '').lower()
                }
                for absence in absences
            ]
            
        except Exception as e:
            self.logger.error(f"Erreur récupération absences: {e}")
            return []
        finally:
            db.close()
    
    def get_real_time_absence_stats(self) -> Dict[str, Any]:
        """
        Statistiques des absences en temps réel pour aujourd'hui
        """
        today = date.today()
        db = SessionProduction()
        try:
            # Total employés actifs
            total_employees = db.query(Employee).filter(
                Employee.is_active == True
            ).count()
            
            # Présents aujourd'hui
            present_today = db.query(Attendance).filter(
                and_(
                    Attendance.date == today,
                    Attendance.status.in_(['present', 'late', 'early_departure'])
                )
            ).count()
            
            # Absents aujourd'hui
            absent_today = db.query(Attendance).filter(
                and_(
                    Attendance.date == today,
                    Attendance.status == 'absent'
                )
            ).count()
            
            # Non encore vérifiés (avant heure limite)
            from app.services.config_manager import config_manager
            absence_limit_str = config_manager.get_value("attendance", "absence_limit")
            try:
                from datetime import datetime
                absence_limit = datetime.strptime(absence_limit_str, "%H:%M").time()
            except:
                raise ValueError(f"❌ absence_limit '{absence_limit_str}' invalide dans la base de données")
                
            if current_time < absence_limit:
                unverified = total_employees - present_today - absent_today
            
            return {
                'date': today.isoformat(),
                'total_employees': total_employees,
                'present_today': present_today,
                'absent_today': absent_today,
                'unverified': unverified,
                'absence_rate': round((absent_today / total_employees * 100), 2) if total_employees > 0 else 0,
                'last_check': datetime.now().isoformat(),
                'is_checking_active': current_time >= absence_limit
            }
            
        except Exception as e:
            self.logger.error(f"Erreur stats absences: {e}")
            return {}
        finally:
            db.close()

# Service global
absence_service = AbsenceService()

async def start_absence_monitor():
    """Démarrer le moniteur d'absences"""
    await absence_service.start_absence_monitor()
