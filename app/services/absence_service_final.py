from datetime import datetime, date, time, timedelta
import asyncio
import logging
import re
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from app.database import SessionProduction, SessionPresence
# Assure-toi que ces modèles correspondent à ta structure réelle
from app.models.production import Employee, Attendance  # Utiliser Employee et Attendance depuis production
# from app.models.settings import AgentCache  # Plus nécessaire - n'existe pas dans la BDD
from app.services.config_manager import config_manager

logger = logging.getLogger(__name__)

class UltraAbsenceService:
    def __init__(self):
        self.check_interval = 60  # Vérification toutes les minutes

    async def start_ultra_monitor(self):
        """Lance la boucle de surveillance des absences."""
        logger.info("🚀 Démarrage du service d'absences DYNAMIQUE UNIGOM")
        while True:
            try:
                await self.check_and_mark_absences_ultra()
                await asyncio.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"❌ Erreur critique dans le monitoring: {e}")
                await asyncio.sleep(10)  # Pause courte avant de réessayer

    async def check_and_mark_absences_ultra(self):
        """Vérifie et met à jour les statuts tout au long de la journée."""
        now = datetime.now()
        current_time_only = now.time()
        current_date = now.date()
        current_weekday = now.isoweekday()  # 1=Lundi, 7=Dimanche

        # Récupérer les jours ouvrables depuis la base de données - MÊME SYSTÈME que workDays
        try:
            # Utiliser le même système que workDays.{day}
            day_mapping = {
                1: 'monday',    # Lundi
                2: 'tuesday',   # Mardi  
                3: 'wednesday', # Mercredi
                4: 'thursday',  # Jeudi
                5: 'friday',    # Vendredi
                6: 'saturday',  # Samedi
                7: 'sunday'     # Dimanche
            }
            
            current_day_key = day_mapping[current_weekday]
            is_work_day = config_manager.get_value("workDays", current_day_key, "false") == "true"
            
            # Vérifier si aujourd'hui est un jour ouvrable
            if not is_work_day:
                day_names = {1: 'Lundi', 2: 'Mardi', 3: 'Mercredi', 4: 'Jeudi', 5: 'Vendredi', 6: 'Samedi', 7: 'Dimanche'}
                logger.info(f"📅 {day_names[current_weekday]} - Pas de surveillance (jour non ouvrable)")
                return
        except Exception as e:
            logger.error(f"❌ Erreur lecture work_days: {e}")
            # PLUS DE FALLBACK - La BDD doit être complète
            raise ValueError(f"❌ Configuration workDays incomplète dans la base de données: {e}")

        try:
            # Récupération dynamique du seuil depuis la config ou BDD - MÊMES CLÉS que frontend
            work_start_time_str = config_manager.get_value("attendance", "work_start_time")
            grace_period_str = config_manager.get_value("attendance", "grace_period")  # CORRIGÉ: grace_period au lieu de grace_limit
            work_start_time = datetime.strptime(work_start_time_str, "%H:%M").time()
            
            # Ajouter le délai de grâce
            grace_period_minutes = 15
            if grace_period_str:
                match = re.match(r'(\d+)', grace_period_str)
                if match:
                    grace_period_minutes = int(match.group(1))
            grace_limit = (datetime.combine(current_date, work_start_time) + 
                          timedelta(minutes=grace_period_minutes)).time()
            
            logger.info(f"🕐 Heure actuelle: {current_time_only}, Début travail: {work_start_time}, Limite grâce: {grace_limit}")
            
        except Exception as e:
            logger.error(f"❌ Erreur configuration absence: {e}")
            raise ValueError(f"❌ Configuration attendance incomplète dans la base de données: {e}")

        # Exécuter tout au long de la journée pour mettre à jour les statuts
        await self.mark_automatic_absences(current_date, now)

    async def mark_automatic_absences(self, target_date: date, current_time: datetime):
        """Identifie les employés absents, présents et en retard et les enregistre."""
        with SessionProduction() as db_prod:
            with SessionPresence() as db_pres:
                try:
                    # 1. Lister les employés actifs
                    active_employees = db_prod.query(Employee).filter(
                        Employee.is_active == 1
                    ).all()

                    # 2. Sécurité : Lister les IDs valides des employés pour éviter les erreurs
                    # Comme agent_cache n'existe pas, on utilise directement les employés actifs
                    valid_uuids = {str(emp.id).strip() for emp in active_employees}
                    
                    # 3. Récupérer tous les employés qui ont déjà un enregistrement aujourd'hui
                    today_records = db_pres.query(Attendance).filter(
                        func.date(Attendance.date) == target_date
                    ).all()
                    recorded_uuids = {str(row.agent_uuid).strip() for row in today_records}

                    logger.info(f"👥 Employés actifs: {len(active_employees)}, Déjà enregistrés: {len(recorded_uuids)}")

                    # 4. Récupérer TOUS les paramètres de timing depuis la base de données
                    work_start_time_str = config_manager.get_value("attendance", "work_start_time")
                    work_end_time_str = config_manager.get_value("attendance", "work_end_time")
                    entry_start_time_str = config_manager.get_value("attendance", "entry_start_time")
                    entry_deadline_str = config_manager.get_value("attendance", "entry_deadline")
                    exit_start_time_str = config_manager.get_value("attendance", "exit_start_time")
                    exit_end_time_str = config_manager.get_value("attendance", "exit_end_time")
                    grace_period_str = config_manager.get_value("attendance", "grace_period")
                    auto_mark_absent = config_manager.get_value("attendance", "auto_mark_absent")
                    
                    # Vérification que tous les paramètres requis sont présents
                    required_params = {
                        'work_start_time': work_start_time_str,
                        'work_end_time': work_end_time_str,
                        'entry_start_time': entry_start_time_str,
                        'entry_deadline': entry_deadline_str,
                        'exit_start_time': exit_start_time_str,
                        'exit_end_time': exit_end_time_str,
                        'grace_period': grace_period_str,
                        'auto_mark_absent': auto_mark_absent
                    }
                    
                    missing_params = [key for key, value in required_params.items() if value is None]
                    if missing_params:
                        raise ValueError(f"❌ Paramètres manquants dans la base de données: {', '.join(missing_params)}")
                    
                    # Conversion des heures
                    work_start_time = datetime.strptime(work_start_time_str, "%H:%M").time()
                    work_end_time = datetime.strptime(work_end_time_str, "%H:%M").time()
                    entry_start_time = datetime.strptime(entry_start_time_str, "%H:%M").time()
                    entry_deadline = datetime.strptime(entry_deadline_str, "%H:%M").time()
                    exit_start_time = datetime.strptime(exit_start_time_str, "%H:%M").time()
                    exit_end_time = datetime.strptime(exit_end_time_str, "%H:%M").time()
                    
                    # Gestion du délai de grâce - 100% depuis BDD, pas de défaut
                    grace_period_minutes = 0
                    if grace_period_str:
                        match = re.match(r'(\d+)', grace_period_str)
                        if match:
                            grace_period_minutes = int(match.group(1))
                    else:
                        raise ValueError("❌ grace_period ne peut pas être vide dans la base de données")
                    
                    # LOGIQUE EXACTE basée sur la BDD: Le marquage des absences commence après la période de sortie
                    if auto_mark_absent == "true":
                        absence_marking_time = exit_end_time  # Après la fin de période de sortie (18:00)
                    else:
                        absence_marking_time = None  # Pas de marquage automatique
                        
                    logger.info(f"🕐 Session: Entrée {entry_start_time}→{entry_deadline}, Sortie {exit_start_time}→{exit_end_time}")
                    logger.info(f"🕐 Travail officiel: {work_start_time}→{work_end_time}, Marquage absences: {absence_marking_time or 'Désactivé'}")

                    for employee in active_employees:
                        emp_id = str(employee.id).strip()  # Utiliser employee.id au lieu de biometric_id

                        # --- PROTECTION CONTRE L'ERREUR 1452 (Clé étrangère) ---
                        if emp_id not in valid_uuids:
                            logger.warning(f"⚠️ Employé {employee.name} non trouvé dans le cache: {emp_id}")
                            continue 

                        # --- NOUVELLE LOGIQUE: Vérification complète entrée+sortie ---
                        # Récupérer tous les enregistrements de l'employé aujourd'hui
                        employee_records = [r for r in today_records if str(r.agent_uuid).strip() == emp_id]
                        
                        if not employee_records:
                            # Aucun enregistrement aujourd'hui
                            if absence_marking_time and current_time.time() >= absence_marking_time:
                                # Après l'heure de fin de travail, marquer comme absent
                                await self.create_automatic_absence(db_pres, employee, target_date, current_time)
                            else:
                                logger.debug(f"⏰ En attente pour {employee.name} (avant heure de fin travail: {absence_marking_time or 'config désactivée'})")
                        else:
                            # L'employé a des enregistrements, vérifier s'ils sont complets (entrée+sortie)
                            has_time_in = any(r.time_in for r in employee_records if r.time_in and r.time_in.strip())
                            has_time_out = any(r.time_out for r in employee_records if r.time_out and r.time_out.strip())
                            
                            if has_time_in and has_time_out:
                                # Journée complète - employé présent
                                logger.debug(f"✅ {employee.name} journée complète (entrée+sortie)")
                                await self.update_complete_day_status(db_pres, employee, target_date, current_time, work_start_time, work_end_time, employee_records)
                            elif absence_marking_time and current_time.time() >= absence_marking_time:
                                # Après l'heure de fin mais journée incomplète
                                if has_time_in and not has_time_out:
                                    # A pointé l'entrée mais pas la sortie
                                    logger.warning(f"⚠️ {employee.name} sortie manquante, marquage incomplet")
                                    await self.mark_incomplete_day(db_pres, employee, target_date, current_time, "missing_exit")
                                elif not has_time_in:
                                    # N'a jamais pointé
                                    await self.create_automatic_absence(db_pres, employee, target_date, current_time)
                            else:
                                logger.debug(f"⏰ {employee.name} en attente (journée incomplète mais avant fin travail)")
                    
                    # Commit groupé pour de meilleures performances
                    # db_pres.commit()
                    logger.info(f"✅ Marquage des statuts terminé pour {target_date}")
                    
                except Exception as e:
                    logger.error(f"❌ Erreur lors du marquage des statuts: {e}")
                    db_pres.rollback()
                    raise

    async def update_employee_status(self, db: Session, employee: Employee, target_date: date, current_time: datetime, work_start_time: time, grace_limit: time):
        """Met à jour le statut d'un employé (présent/retard) si nécessaire."""
        emp_id = str(employee.id).strip()  # Utiliser employee.id
        
        # Récupérer l'enregistrement du jour
        record = db.query(Attendance).filter(
            and_(
                Attendance.agent_uuid == emp_id,
                func.date(Attendance.date) == target_date
            )
        ).first()

        if not record:
            return

        # Si l'enregistrement est déjà marqué comme absent, ne pas le changer
        if record.status == 'absent':
            logger.debug(f"📝 {employee.name} déjà marqué absent, pas de mise à jour")
            return

        # Déterminer le statut basé sur l'heure d'arrivée
        arrival_time = current_time.time()
        
        if arrival_time <= work_start_time:
            # À l'heure ou en avance
            new_status = 'present'
            notes = f'AUTO-PRESENT ({current_time.strftime("%H:%M")})'
        elif arrival_time <= grace_limit:
            # En retard mais dans le délai de grâce
            new_status = 'late'
            notes = f'AUTO-RETARD ({current_time.strftime("%H:%M")}) - Dans délai de grâce'
        else:
            # En retard après le délai de grâce
            new_status = 'late'
            notes = f'AUTO-RETARD ({current_time.strftime("%H:%M")}) - Hors délai de grâce'

        # Mettre à jour si le statut a changé
        if record.status != new_status:
            old_status = record.status
            record.status = new_status
            record.notes = notes
            record.updated_at = current_time
            logger.info(f"📝 {employee.name}: {old_status} → {new_status} à {current_time.strftime('%H:%M')}")
        else:
            logger.debug(f"✅ {employee.name} statut inchangé: {new_status}")

    async def create_automatic_absence(self, db: Session, employee: Employee, target_date: date, current_time: datetime):
        """Crée l'entrée d'absence dans la base de données."""
        # Récupérer toutes les configurations depuis la base de données - 100% BDD, pas de fallback
        start_time_str = config_manager.get_value("attendance", "work_start_time")
        end_time_str = config_manager.get_value("attendance", "work_end_time")
        
        # Vérification obligatoire des paramètres
        if not start_time_str or not end_time_str:
            raise ValueError("❌ work_start_time et work_end_time doivent être définis dans la base de données")
        
        start_time = datetime.strptime(start_time_str, "%H:%M").time()
        end_time = datetime.strptime(end_time_str, "%H:%M").time()
        
        # Création de l'objet Attendance avec tous les champs requis
        absence = Attendance(
            agent_uuid=str(employee.id).strip(),  # Utiliser employee.id
            date=target_date,
            time_in=start_time.strftime('%H:%M'),  # Entrée depuis BDD
            time_out=end_time.strftime('%H:%M'),  # Sortie depuis BDD
            status='absent',
            notes=f'AUTO-ABSENCE ({current_time.strftime("%H:%M")}) - Non pointé',
            device_id='SYSTEM_AUTO',
            sync_status='synced',
            timezone='Africa/Lubumbashi'
            # createdAt et updatedAt sont gérés automatiquement
        )
        db.add(absence)
        db.commit()  # Commit immédiat pour assurer l'insertion
        logger.warning(f"⚠️ Absence générée : {employee.name} (ID: {employee.id})")

    async def update_complete_day_status(self, db: Session, employee: Employee, target_date: date, current_time: datetime, work_start_time: time, work_end_time: time, employee_records):
        """Met à jour le statut pour une journée complète (entrée+sortie)."""
        emp_id = str(employee.id).strip()
        
        # Trouver le meilleur enregistrement (celui avec time_in et time_out)
        complete_record = None
        for record in employee_records:
            if record.time_in and record.time_out and record.time_in.strip() and record.time_out.strip():
                complete_record = record
                break
        
        if not complete_record:
            # Créer un enregistrement consolidé si nécessaire
            complete_record = await self.consolidate_day_records(db, employee, target_date, current_time, employee_records)
        
        if complete_record:
            # Analyser les heures pour déterminer le statut
            try:
                time_in_dt = datetime.strptime(complete_record.time_in, "%H:%M")
                arrival_time = time_in_dt.time()
                
                if arrival_time <= work_start_time:
                    new_status = 'present'
                    notes = f'JOURNÉE COMPLÈTE - Présent ({complete_record.time_in} → {complete_record.time_out})'
                else:
                    new_status = 'late'
                    notes = f'JOURNÉE COMPLÈTE - Retard ({complete_record.time_in} → {complete_record.time_out})'
                
                # Mettre à jour le statut
                if complete_record.status != new_status:
                    old_status = complete_record.status
                    complete_record.status = new_status
                    complete_record.notes = notes
                    complete_record.updated_at = current_time
                    logger.info(f"✅ {employee.name}: {old_status} → {new_status} (journée complète)")
                    
            except Exception as e:
                logger.error(f"❌ Erreur analyse heures pour {employee.name}: {e}")

    async def mark_incomplete_day(self, db: Session, employee: Employee, target_date: date, current_time: datetime, reason: str):
        """Marque une journée incomplète (sortie manquante, etc.)."""
        emp_id = str(employee.id).strip()
        
        # Récupérer l'enregistrement existant
        record = db.query(Attendance).filter(
            and_(
                Attendance.agent_uuid == emp_id,
                func.date(Attendance.date) == target_date
            )
        ).first()
        
        if record:
            # Mettre à jour l'enregistrement existant
            if reason == "missing_exit":
                record.status = 'incomplete'
                record.notes = f'JOURNÉE INCOMPLÈTE - Sortie manquante (pointé à {record.time_in})'
                record.time_out = "--:--"  # Indiquer sortie manquante
            else:
                record.status = 'incomplete'
                record.notes = f'JOURNÉE INCOMPLÈTE - {reason}'
            
            record.updated_at = current_time
            logger.warning(f"⚠️ {employee.name}: journée incomplète marquée ({reason})")
        else:
            # Créer un nouvel enregistrement incomplet - 100% BDD, pas de fallback
            start_time_str = config_manager.get_value("attendance", "work_start_time")
            if not start_time_str:
                raise ValueError("❌ work_start_time doit être défini dans la base de données pour créer un enregistrement incomplet")
            
            start_time = datetime.strptime(start_time_str, "%H:%M").time()
            
            incomplete = Attendance(
                agent_uuid=emp_id,
                date=target_date,
                time_in=start_time.strftime('%H:%M'),
                time_out="--:--",
                status='incomplete',
                notes=f'JOURNÉE INCOMPLÈTE - {reason}',
                device_id='SYSTEM_AUTO',
                sync_status='synced',
                timezone='Africa/Lubumbashi'
            )
            db.add(incomplete)
            logger.warning(f"⚠️ {employee.name}: enregistrement incomplet créé ({reason})")

    async def consolidate_day_records(self, db: Session, employee: Employee, target_date: date, current_time: datetime, employee_records):
        """Consolide plusieurs enregistrements en un seul enregistrement complet."""
        emp_id = str(employee.id).strip()
        
        # Trouver le time_in le plus tôt et le time_out le plus tard
        earliest_time_in = None
        latest_time_out = None
        
        for record in employee_records:
            if record.time_in and record.time_in.strip():
                if earliest_time_in is None or record.time_in < earliest_time_in:
                    earliest_time_in = record.time_in
            
            if record.time_out and record.time_out.strip() and record.time_out != "--:--":
                if latest_time_out is None or record.time_out > latest_time_out:
                    latest_time_out = record.time_out
        
        if earliest_time_in and latest_time_out:
            # Mettre à jour le premier enregistrement avec les heures consolidées
            first_record = employee_records[0]
            first_record.time_in = earliest_time_in
            first_record.time_out = latest_time_out
            first_record.updated_at = current_time
            first_record.notes = f'CONSOLIDÉ ({earliest_time_in} → {latest_time_out})'
            
            # Supprimer les autres enregistrements dupliqués
            for record in employee_records[1:]:
                db.delete(record)
            
            logger.info(f"🔄 {employee.name}: journée consolidée ({earliest_time_in} → {latest_time_out})")
            return first_record
        
        return None

# Exportation de l'instance pour app/main.py
ultra_absence_service = UltraAbsenceService()
absence_service = ultra_absence_service  # Alias pour compatibilité avec auth.py

async def start_ultra_absence_monitor():
    """Point d'entrée asynchrone pour le runner de l'application."""
    await ultra_absence_service.start_ultra_monitor()