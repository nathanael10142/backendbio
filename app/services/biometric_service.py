from datetime import datetime, time, timedelta
from typing import Optional, Dict, Any, List
import pytz
import logging
from app.models.production import Attendance, RejectedLog
from app.models.settings import BiometricTerminal
from sqlalchemy.orm import Session
from app.services.config_manager import get_config_manager

# Configuration logging
logger = logging.getLogger(__name__)

class BiometricService:
    def __init__(self, db: Session = None):
        self.db = db
        self.config_manager = None
        self.timezone = None
        self.goma_tz = None
        self.logger = logging.getLogger(f"{__name__}.BiometricService")
        
        if db:
            self._initialize_config(db)
    
    def _initialize_config(self, db: Session):
        """Initialize configuration from database"""
        self.config_manager = get_config_manager(db)
        self.timezone = self.config_manager.get_value('system', 'timezone', 'Africa/Lubumbashi')
        self.goma_tz = pytz.timezone(self.timezone)
        self.logger.info(f"BiometricService initialise - Timezone: {self.timezone}")
        
    def get_goma_time(self, dt: datetime = None) -> datetime:
        """Retourner l'heure configurée depuis la BDD"""
        if not self.config_manager:
            # PLUS DE FALLBACK - La BDD doit être configurée
            raise ValueError("❌ BiometricService non initialisé avec config_manager")
        
        if dt is None:
            dt = datetime.now(pytz.UTC)
        elif dt.tzinfo is None:
            dt = dt.replace(tzinfo=pytz.UTC)
        return dt.astimezone(self.goma_tz)
        
    def convert_to_local_time(self, utc_time: datetime) -> datetime:
        """Convert UTC time to KINYUMBA timezone (CAT - UTC+2)"""
        return self.get_goma_time(utc_time)
    
    def determine_attendance_status(self, check_time: datetime, db: Session, event_type: str = 'check_in') -> str:
        """
        Determine attendance status based on check time - 100% DATABASE-FIRST
        Charge toutes les heures depuis system_settings au lieu de hardcoder
        """
        # S'assurer que le ConfigManager est initialisé
        if not self.config_manager:
            self._initialize_config(db)
        
        # 🔥 CHARGEMENT DYNAMIQUE COMPLET DEPUIS LA BDD - PLUS DE HARDCODING
        if event_type == 'check_in':
            # Configuration pour les entrées - utiliser les clés du FRONTEND
            work_start_str = self.config_manager.get_value('attendance', 'work_start_time')
            work_end_str = self.config_manager.get_value('attendance', 'work_end_time')
            grace_period_str = self.config_manager.get_value('attendance', 'grace_limit')
            
            # Vérifier que les valeurs existent
            if not work_start_str or not work_end_str:
                self.logger.error("❌ Heures de travail non configurées dans la base de données")
                return {"status": "error", "message": "Configuration manquante"}
            
            grace_period = int(grace_period_str) if grace_period_str else 5
            try:
                work_start = datetime.strptime(work_start_str, "%H:%M").time()
                work_end = datetime.strptime(work_end_str, "%H:%M").time()
                grace_period = int(grace_period_str)
                
                # entry_deadline = work_start + 2 heures (max toléré)
                entry_deadline_dt = datetime.combine(datetime.today().date(), work_start) + timedelta(hours=2)
                entry_deadline = entry_deadline_dt.time()
                
                # grace_limit = entry_deadline + grace_period minutes
                grace_limit_dt = entry_deadline_dt + timedelta(minutes=grace_period)
                grace_limit = grace_limit_dt.time()
                
            except (ValueError, TypeError) as e:
                self.logger.error(f"Erreur format heures BDD: {e}")
                grace_limit = datetime.strptime("10:05", "%H:%M").time()
            
            local_time = self.convert_to_local_time(check_time).time()
            
            # Autoriser les check-ins jusqu'à 2 heures avant le début de travail
            early_start_dt = datetime.combine(datetime.today().date(), work_start) - timedelta(hours=2)
            early_start = early_start_dt.time()
            
            if early_start <= local_time <= work_start:
                return "early"  # En avance mais acceptable
            elif work_start < local_time <= entry_deadline:
                return "present"  # À l'heure
            elif entry_deadline < local_time <= grace_limit:
                return "late"  # En retard mais acceptable
            else:
                return "rejected_time"  # Trop tard ou trop tôt
                
        elif event_type == 'check_out':
            # Configuration pour les sorties - utiliser les clés du FRONTEND
            work_end_str = self.config_manager.get_value('attendance', 'work_end_time')
            allow_early_out = self.config_manager.get_value('attendance', 'allow_early_out')
            
            if not work_end_str:
                self.logger.error("❌ Heure de fin non configurée dans la base de données")
                return {"status": "error", "message": "Configuration manquante"}
            
            try:
                work_end = datetime.strptime(work_end_str, "%H:%M").time()
                allow_early = allow_early_out.lower() == 'true'
            except (ValueError, TypeError) as e:
                self.logger.error(f"Erreur format heures BDD: {e}")
            
            local_time = self.convert_to_local_time(check_time).time()
            
            # Si sortie anticipée non autorisée et avant l'heure de fin
            if not allow_early and local_time < work_end:
                return "rejected_early_out"  # Trop tôt = REJET
            
            return "valid_out"  # Sortie valide
        
        return "invalid_event_type"
    
    def can_check_out(self, agent_uuid: str, check_time: datetime, db: Session) -> tuple[bool, str]:
        """
        Check if employee can check out
        Must have checked in first
        """
        local_date = self.convert_to_local_time(check_time).date()
        
        # Check if employee has checked in today
        attendance = db.query(Attendance).filter(
            Attendance.agent_uuid == agent_uuid,
            Attendance.date == local_date,
            Attendance.time_in.isnot(None)
        ).first()
        
        if not attendance:
            return False, "no_check_in"
        
        if attendance.time_out:
            return False, "already_checked_out"
            
        return True, "allowed"
    
    def process_attendance_event(self, event_data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """
        Traiter un événement de présence avec logique métier complète - 100% DATABASE-FIRST
        Règles : Entrée ET Sortie requises pour être présent
        """
        try:
            # S'assurer que le ConfigManager est initialisé
            if not self.config_manager:
                self._initialize_config(db)
            
            # Récupérer les règles métiers depuis la BDD
            require_both = self.config_manager.get_value('attendance', 'require_both_checkin_checkout', 'true') == 'true'
            allow_checkout_without_checkin = self.config_manager.get_value('attendance', 'allow_checkout_without_checkin', 'false') == 'true'
            checkout_required = self.config_manager.get_value('attendance', 'checkout_time_required', 'true') == 'true'
            
            # Extraire les données de l'événement
            device_id = event_data.get('device_id', 'UNKNOWN')
            employee_no = event_data.get('employee_no')
            event_type = event_data.get('event_type')
            check_time = datetime.fromisoformat(event_data['timestamp'].replace('Z', '+00:00'))
            
            # Convertir en heure locale
            configured_time = self.convert_to_local_time(check_time)
            configured_date = configured_time.date()
            
            # Trouver l'agent
            agent_uuid = self.find_agent_by_biometric_id(employee_no, db)
            if not agent_uuid:
                event_data['timestamp_kinyumba'] = configured_time.isoformat()
                self.store_rejected_log(event_data, "agent_not_found", db, device_id)
                return {"status": "rejected", "reason": "agent_not_found"}
            
            # Vérifier les règles de sortie
            if event_type == 'check_out':
                if not allow_checkout_without_checkin:
                    # Vérifier si l'agent a pointé à l'entrée aujourd'hui
                    has_checkin = db.query(Attendance).filter(
                        Attendance.agent_uuid == agent_uuid,
                        Attendance.date == configured_date,
                        Attendance.time_in.isnot(None),
                        Attendance.time_out.is_(None)  # Pas encore de sortie
                    ).first()
                    
                    if not has_checkin:
                        event_data['timestamp_kinyumba'] = configured_time.isoformat()
                        self.store_rejected_log(event_data, "no_checkin_found", db, device_id)
                        return {"status": "rejected", "reason": "no_checkin_required"}
            
            # Vérifier les heures de sortie autorisées
            if event_type == 'check_out':
                checkout_start_str = self.config_manager.get_value('attendance', 'checkout_start_time', '15:30')
                checkout_deadline_str = self.config_manager.get_value('attendance', 'checkout_deadline', '18:00')
                
                try:
                    checkout_start = datetime.strptime(checkout_start_str, "%H:%M").time()
                    checkout_deadline = datetime.strptime(checkout_deadline_str, "%H:%M").time()
                    current_time = configured_time.time()
                    
                    if not (checkout_start <= current_time <= checkout_deadline):
                        event_data['timestamp_kinyumba'] = configured_time.isoformat()
                        self.store_rejected_log(event_data, "invalid_checkout_time", db, device_id)
                        return {"status": "rejected", "reason": "checkout_time_not_allowed"}
                except ValueError as e:
                    self.logger.error(f"Erreur parsing heures sortie: {e}")
            
            # Process based on event type
            if event_type == 'check_in':
                return self.process_check_in(agent_uuid, configured_time, configured_date, event_data, db, device_id)
            elif event_type == 'check_out':
                return self.process_check_out_with_rules(agent_uuid, configured_time, configured_date, event_data, db, device_id, require_both, checkout_required)
            else:
                event_data['timestamp_kinyumba'] = configured_time.isoformat()
                self.store_rejected_log(event_data, "invalid_event_type", db, device_id)
                return {"status": "rejected", "reason": "invalid_event_type"}
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def process_check_out_with_rules(self, agent_uuid: str, configured_time: datetime, configured_date: datetime, 
                                 event_data: Dict[str, Any], db: Session, device_id: str = None,
                                 require_both: bool = True, checkout_required: bool = True) -> Dict[str, Any]:
        """
        Traiter le pointage de sortie avec règles métier
        """
        try:
            # Récupérer les règles pour cette méthode
            allow_checkout_without_checkin = self.config_manager.get_value('attendance', 'allow_checkout_without_checkin', 'false') == 'true'
            
            # Rechercher l'enregistrement de présence du jour
            attendance = db.query(Attendance).filter(
                Attendance.agent_uuid == agent_uuid,
                Attendance.date == configured_date
            ).first()
            
            if not attendance:
                # Pas d'entrée aujourd'hui
                if not allow_checkout_without_checkin:
                    event_data['timestamp_kinyumba'] = configured_time.isoformat()
                    self.store_rejected_log(event_data, "no_checkin_today", db, device_id)
                    return {"status": "rejected", "reason": "no_checkin_today"}
                
                # Créer un enregistrement avec seulement la sortie
                attendance = Attendance(
                    agent_uuid=agent_uuid,
                    date=configured_date,
                    time_in=None,  # Pas d'entrée
                    time_out=configured_time.strftime('%H:%M'),
                    status="incomplete",  # Incomplet sans entrée
                    timezone=self.timezone,
                    timestamp_kinyumba=configured_time,
                    device_id=device_id,
                    created_at=self.get_goma_time(),
                    updated_at=self.get_goma_time()
                )
                db.add(attendance)
                db.commit()
                
                event_data['timestamp_kinyumba'] = configured_time.isoformat()
                self.logger.info(f"Sortie sans entrée enregistrée: {agent_uuid} à {configured_time}")
                return {"status": "checkout_only", "message": "checkout_without_checkin"}
            
            # Mettre à jour la sortie
            if attendance.time_out:
                event_data['timestamp_kinyumba'] = configured_time.isoformat()
                self.store_rejected_log(event_data, "already_checked_out", db, device_id)
                return {"status": "rejected", "reason": "already_checked_out"}
            
            attendance.time_out = configured_time.strftime('%H:%M')
            attendance.device_id = device_id
            attendance.updated_at = self.get_goma_time()
            
            # Appliquer la logique de présence
            if require_both:
                if attendance.time_in:
                    # Les deux pointages existent
                    attendance.status = "present"
                    event_data['timestamp_kinyumba'] = configured_time.isoformat()
                    self.logger.info(f"Présence complète: {agent_uuid} - Entrée: {attendance.time_in}, Sortie: {attendance.time_out}")
                    return {"status": "present", "message": "complete_attendance"}
                else:
                    # Seulement la sortie
                    attendance.status = "incomplete"
                    event_data['timestamp_kinyumba'] = configured_time.isoformat()
                    self.logger.warning(f"Présence incomplète: {agent_uuid} - Sortie seulement: {attendance.time_out}")
                    return {"status": "incomplete", "message": "checkout_only"}
            else:
                # Logique simple : mise à jour du statut existant
                attendance.status = attendance.status or "present"
                event_data['timestamp_kinyumba'] = configured_time.isoformat()
                return {"status": "updated", "message": "checkout_recorded"}
            
        except Exception as e:
            self.logger.error(f"Erreur traitement sortie: {e}")
            event_data['timestamp_kinyumba'] = configured_time.isoformat()
            self.store_rejected_log(event_data, "checkout_error", db, device_id)
            return {"status": "error", "message": str(e)}
        finally:
            try:
                db.commit()
            except Exception as commit_error:
                self.logger.error(f"Erreur commit sortie: {commit_error}")
                db.rollback()
    
    def process_check_in(self, agent_uuid: str, configured_time: datetime, configured_date: datetime, 
                         event_data: Dict[str, Any], db: Session, device_id: str = None) -> Dict[str, Any]:
        """Process check-in event avec configuration BDD et device_id obligatoire"""
        
        # Vérifier que device_id est fourni
        if not device_id:
            self.logger.error("device_id manquant pour le check-in")
            event_data['timestamp_kinyumba'] = configured_time.isoformat()
            self.store_rejected_log(event_data, "missing_device_id", db, device_id)
            return {"status": "rejected", "reason": "missing_device_id"}
        
        # Check if already checked in today
        existing = db.query(Attendance).filter(
            Attendance.agent_uuid == agent_uuid,
            Attendance.date == configured_date
        ).first()
        
        # Determine status avec configuration complète
        status = self.determine_attendance_status(configured_time, db, 'check_in')
        
        if status == "rejected_time":
            event_data['timestamp_kinyumba'] = configured_time.isoformat()
            self.store_rejected_log(event_data, "outside_allowed_time", db, device_id)
            return {"status": "rejected", "reason": "outside_allowed_time"}
        
        # Convertir "early" en "present" pour la base de données (arrivée valide)
        attendance_status = "present" if status == "early" else status
        
        # Create or update attendance record avec device_id
        if existing:
            # Si c'est une absence automatique, permettre le remplacement
            if existing.status == "absent" and existing.time_in == "08:00:00":
                # Remplacer l'absence automatique par le pointage réel
                existing.time_in = configured_time.strftime('%H:%M:%S')
                existing.status = attendance_status
                existing.device_id = device_id  # Enregistrer le device_id
                existing.updated_at = self.get_goma_time()
                existing.notes = f"Pointage réel remplaçant absence automatique - {configured_time.strftime('%H:%M:%S')} ({self.timezone})"
                self.logger.info(f"Absence automatique remplacée par pointage réel: {agent_uuid} à {configured_time.strftime('%H:%M:%S')} ({self.timezone})")
            elif existing.time_in and existing.status != "absent":
                # Véritable doublon de pointage
                event_data['timestamp_kinyumba'] = configured_time.isoformat()
                self.store_rejected_log(event_data, "duplicate_check_in", db, device_id)
                return {"status": "rejected", "reason": "duplicate_check_in"}
            else:
                # Autre cas, mettre à jour
                existing.time_in = configured_time.strftime('%H:%M:%S')
                existing.status = attendance_status
                existing.device_id = device_id  # Enregistrer le device_id
                existing.updated_at = self.get_goma_time()
        else:
            # Nouveau pointage avec device_id obligatoire
            attendance = Attendance(
                agent_uuid=agent_uuid,
                date=configured_date,
                time_in=configured_time.strftime('%H:%M:%S'),
                status=attendance_status,
                timezone=self.timezone,
                timestamp_kinyumba=configured_time,
                device_id=device_id,  # Enregistrer le device_id
                created_at=self.get_goma_time(),
                updated_at=self.get_goma_time()
            )
            db.add(attendance)
        
        db.commit()
        
        return {
            "status": "success",
            "action": "check_in",
            "agent_uuid": agent_uuid,
            "time_configured": configured_time.isoformat(),
            "timezone": self.timezone,
            "attendance_status": status,
            "device_id": device_id
        }
    
    def process_check_out(self, agent_uuid: str, configured_time: datetime, configured_date: datetime,
                          event_data: Dict[str, Any], db: Session, device_id: str = None) -> Dict[str, Any]:
        """Process check-out event avec validation complète et device_id obligatoire"""
        
        # Vérifier que device_id est fourni
        if not device_id:
            self.logger.error("device_id manquant pour le check-out")
            event_data['timestamp_kinyumba'] = configured_time.isoformat()
            self.store_rejected_log(event_data, "missing_device_id", db, device_id)
            return {"status": "rejected", "reason": "missing_device_id"}
        
        # Valider l'heure de sortie avec configuration BDD
        checkout_status = self.determine_attendance_status(configured_time, db, 'check_out')
        
        if checkout_status == "rejected_early_out":
            event_data['timestamp_kinyumba'] = configured_time.isoformat()
            self.store_rejected_log(event_data, "early_checkout_not_allowed", db, device_id)
            return {"status": "rejected", "reason": "early_checkout_not_allowed"}
        
        # Check if can check out (doit avoir un check-in valide)
        can_checkout, reason = self.can_check_out(agent_uuid, configured_time, db)
        
        if not can_checkout:
            event_data['timestamp_kinyumba'] = configured_time.isoformat()
            self.store_rejected_log(event_data, reason, db, device_id)
            return {"status": "rejected", "reason": reason}
        
        # Update check-out time avec device_id
        attendance = db.query(Attendance).filter(
            Attendance.agent_uuid == agent_uuid,
            Attendance.date == configured_date
        ).first()
        
        attendance.time_out = configured_time
        attendance.device_id = device_id  # Enregistrer le device_id pour le check-out aussi
        attendance.updated_at = self.get_goma_time()
        db.commit()
        
        return {
            "status": "success",
            "action": "check_out",
            "agent_uuid": agent_uuid,
            "time_configured": configured_time.isoformat(),
            "timezone": self.timezone,
            "device_id": device_id,
            "checkout_status": checkout_status
        }
    
    def store_rejected_log(self, event_data: Dict[str, Any], reason: str, db: Session, device_id: str = None):
        """Store rejected attendance log avec configuration BDD"""
        from datetime import datetime
        
        # S'assurer que le ConfigManager est initialisé
        if not self.config_manager:
            self._initialize_config(db)
        
        # Utiliser le device_id fourni ou celui de la config
        if not device_id:
            device_id = self.config_manager.get_value('configuration', 'device_id', 'UNKNOWN')
        
        # CRITIQUE : Toujours utiliser timestamp_kinyumba si disponible
        timestamp = event_data.get('timestamp_kinyumba') or event_data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        elif timestamp is None:
            timestamp = self.get_goma_time()
        else:
            timestamp = self.get_goma_time(timestamp)
        
        rejected_log = RejectedLog(
            device_id=device_id,
            employee_no=event_data.get('employee_no'),
            timestamp=timestamp,
            event_type=event_data.get('event_type'),
            rejection_reason=reason,
            raw_data=str(event_data),
            timezone=self.timezone,
            timestamp_kinyumba=timestamp,
            created_at=self.get_goma_time()  # CRITIQUE : Heure configurée
        )
        db.add(rejected_log)
        db.commit()
    
    def find_agent_by_biometric_id(self, biometric_id: str, db: Session) -> Optional[str]:
        """
        CRITIQUE : Trouver l'agent UUID depuis le biometric_id
        - Utilise la table employees de rhunigom__database_production
        - Le terminal envoie 00000007 (biometric_id)
        - On cherche dans employees.biometric_id (champ direct)
        - On retourne l'id (UUID) pour les enregistrements de présence
        """
        try:
            from app.database import SessionProduction
            from sqlalchemy import text
            
            self.logger.info(f"Recherche agent par biometric_id: {biometric_id}")
            
            # Connexion à la base Production (rhunigom__database_production)
            production_db = SessionProduction()
            try:
                # RECHERCHE DIRECTE dans la table employees
                # La table employees a un champ biometric_id direct
                # Adapter la requête selon l'environnement (SQLite local vs MySQL production)
                if "sqlite" in str(production_db.bind.url):
                    # Configuration SQLite locale
                    query = text("""
                    SELECT id, name, department, biometric_id, email, is_active 
                    FROM employees 
                    WHERE biometric_id = :biometric_id AND is_active = 1
                    """)
                else:
                    # Configuration MySQL production
                    query = text("""
                    SELECT id, name, department, biometric_id, email, is_active 
                    FROM rhunigom__database_production.employees 
                    WHERE biometric_id = :biometric_id AND is_active = 1
                    """)
                result = production_db.execute(query, {"biometric_id": biometric_id}).fetchone()
                
                if result:
                    agent_id = result[0]  # id (UUID)
                    agent_name = result[1]  # name
                    agent_department = result[2]  # department
                    
                    self.logger.info(f"Agent trouvé par biometric_id: {agent_name}")
                    self.logger.info(f"   Biometric ID: {biometric_id} → UUID: {agent_id}")
                    self.logger.info(f"   Département: {agent_department}")
                    if "sqlite" in str(production_db.bind.url):
                        self.logger.info(f"   Base: SQLite locale - Table: employees")
                    else:
                        self.logger.info(f"   Base: rhunigom__database_production - Table: employees")
                    return agent_id  # Retourner l'UUID pour la table attendances
                else:
                    self.logger.warning(f"Agent non trouvé pour biometric_id: {biometric_id}")
                    self.logger.info(f"   Recherche dans: employees.biometric_id = '{biometric_id}'")
                    return None
                    
            except Exception as inner_e:
                self.logger.error(f"Erreur execution requête agent: {inner_e}")
                return None
            finally:
                production_db.close()
                
        except Exception as e:
            self.logger.error(f"Erreur recherche agent par biometric_id: {e}")
            return None
    
    def mark_absent_employees(self, db: Session):
        """
         CRITIQUE : Marquer les absences avec configuration BDD
        - Récupère les agents depuis rhunigom__database_production.employees
        - Enregistre les absences dans la base Presence (biométrique)
        - Vérifie les jours de travail depuis la base de données
        """
        # S'assurer que le ConfigManager est initialisé
        if not self.config_manager:
            self._initialize_config(db)
        
        # 🔥 VÉRIFIER SI JOUR OUVRABLE - 100% DATABASE-FIRST
        configured_now = self.get_goma_time()
        current_weekday = configured_now.strftime('%A').lower()  # monday, tuesday, etc.
        
        # Mapper les jours de semaine en anglais vers les clés de la BDD
        weekday_mapping = {
            'monday': 'monday',
            'tuesday': 'tuesday', 
            'wednesday': 'wednesday',
            'thursday': 'thursday',
            'friday': 'friday',
            'saturday': 'saturday',
            'sunday': 'sunday'
        }
        
        db_weekday_key = weekday_mapping.get(current_weekday, current_weekday)
        
        # Vérifier si ce jour est un jour de travail
        is_work_day = self.config_manager.get_value('workDays', db_weekday_key, 'false') == 'true'
        
        if not is_work_day:
            self.logger.info(f"📅 {current_weekday.title()} n'est pas un jour ouvrable - Pas de génération d'absences")
            return
        
        self.logger.info(f"✅ {current_weekday.title()} est un jour ouvrable - Génération des absences")
        
        # Configuration des heures depuis la BDD - PLUS DE VALEURS HARDCODEES
        work_end_str = self.config_manager.get_value('attendance', 'work_end_time')
        if not work_end_str:
            self.logger.error("❌ Heure de fin non configurée dans la base de données")
            return
        
        work_end_time = datetime.strptime(work_end_str, "%H:%M").time()
        configured_date = configured_now.date()
        
        # Attendre la fin de journée pour marquer les absences
        if configured_now.time() < work_end_time:
            return
        
        self.logger.info(f"Vérification absences - Heure {self.timezone}: {configured_now.strftime('%H:%M')} (>= {work_end_str})")
        
        # Récupérer les règles métiers
        require_both = self.config_manager.get_value('attendance', 'require_both_checkin_checkout', 'true') == 'true'
        checkout_required = self.config_manager.get_value('attendance', 'checkout_time_required', 'true') == 'true'
        auto_absent_if_missing_checkout = self.config_manager.get_value('attendance', 'auto_absent_if_missing_checkout', 'true') == 'true'
        
        self.logger.info(f"📋 Règles métier: require_both={require_both}, checkout_required={checkout_required}, auto_absent_missing={auto_absent_if_missing_checkout}")
        
        try:
            from app.database import SessionProduction
            
            # Récupérer les agents depuis la base Production
            production_db = SessionProduction()
            try:
                # RECHERCHE DIRECTE dans la table employees
                query = """
                SELECT id, name, department, biometric_id, email, is_active 
                FROM employees 
                WHERE is_active = 1
                """
                results = production_db.execute(query).fetchall()
                
                self.logger.info(f"Agents actifs trouvés: {len(results)} (base employees)")
                
                for result in results:
                    agent_uuid = result[0]  # id (UUID)
                    agent_name = result[1]  # name
                    agent_department = result[2]  # department
                    
                    # Check if already has attendance record for today in base Presence
                    existing = db.query(Attendance).filter(
                        Attendance.agent_uuid == agent_uuid,
                        Attendance.date == configured_date
                    ).first()
                    
                    if not existing:
                        # Mark as absent avec heure configurée dans base Presence
                        attendance = Attendance(
                            agent_uuid=agent_uuid,
                            date=configured_date,
                            status="absent",
                            timezone=self.timezone,
                            timestamp_kinyumba=self.get_goma_time(),
                            created_at=self.get_goma_time(),
                            updated_at=self.get_goma_time()
                        )
                        db.add(attendance)
                        self.logger.info(f"Absence marquée pour {agent_name} ({agent_department}) - {configured_date} ({self.timezone})")
                    else:
                        # Vérifier les règles métiers pour les enregistrements existants
                        if require_both and checkout_required and auto_absent_if_missing_checkout:
                            # Si entrée existe mais pas de sortie, marquer absent
                            if existing.time_in and not existing.time_out:
                                existing.status = "absent"
                                existing.updated_at = self.get_goma_time()
                                self.logger.info(f"Marqué absent (sortie manquante): {agent_name} - Entrée: {existing.time_in}, Pas de sortie")
                            # Si sortie existe mais pas d'entrée, marquer absent
                            elif existing.time_out and not existing.time_in:
                                existing.status = "absent"
                                existing.updated_at = self.get_goma_time()
                                self.logger.info(f"Marqué absent (entrée manquante): {agent_name} - Sortie: {existing.time_out}, Pas d'entrée")
                
            finally:
                production_db.close()
                
        except Exception as e:
            self.logger.error(f"Erreur récupération agents: {e}")
            return
        
        db.commit()
        self.logger.info(f"Vérification absences terminée - {len(results)} agents vérifiés ({self.timezone})")
