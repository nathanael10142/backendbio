from sqlalchemy import Column, Integer, String, DateTime, Text, Enum, Boolean
from app.database import BaseProduction
from datetime import datetime

class Employee(BaseProduction):
    """
    ATTENTION : Cette classe correspond à une VUE (VIEW) dans la base Production.
    On ne peut pas ajouter de colonnes via ALTER TABLE, donc on ne définit 
    que ce qui est réellement présent dans la vue.
    """
    __tablename__ = "employees"
    
    id = Column(String(36), primary_key=True)
    name = Column(Text, nullable=False)
    position = Column(String(12), nullable=True)
    is_active = Column(Integer, nullable=False, default=1)  
    department = Column(String(100), nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(30), nullable=True)
    
    # Les colonnes created_at/updated_at sont retirées ici car absentes de la VUE
    # biometric_id n'existe pas dans la vue, on utilise id à la place

class Agent(BaseProduction):
    __tablename__ = "agents"
    
    id = Column(String(36), primary_key=True)
    matricule = Column(String(20), nullable=False)
    nom = Column(String(255), nullable=False)
    postnom = Column(String(255), nullable=True)
    prenom = Column(String(255), nullable=True)
    sexe = Column(Enum('M', 'F', 'Autres'), nullable=False)
    dateNaissance = Column(DateTime, nullable=False)
    lieuNaissance = Column(String(255), nullable=False)
    nationalite = Column(String(255), nullable=True, default='Congolaise')
    provinceOrigine = Column(String(255), nullable=False)
    villeResidence = Column(String(255), nullable=False)
    adresseComplete = Column(Text, nullable=False)
    telephone = Column(String(255), nullable=True, unique=True)
    email = Column(String(255), nullable=False, unique=True)
    etatCivil = Column(Enum('célibataire', 'marié(e)', 'divorcé(e)', 'veuf(ve)'), nullable=True, default='célibataire')
    photo = Column(String(255), nullable=True)
    statut = Column(Enum('actif', 'suspendu', 'retraité', 'fin de contract', 'revoquer'), nullable=True, default='actif')
    posteId = Column(Integer, nullable=False, index=True)
    gradeId = Column(Integer, nullable=False, index=True)
    categorieId = Column(Integer, nullable=False, index=True)
    affectationId = Column(Integer, nullable=False, index=True)
    chefId = Column(String(36), nullable=True, index=True)
    situationAdministrative = Column(Enum('permanent', 'contractuel', 'stagiaire', 'temporaire'), nullable=True, default='permanent')
    typeAgent = Column(Enum('temps plein', 'temps partiel'), nullable=True, default='temps plein')
    dateEmbauche = Column(DateTime, nullable=True)
    numCnas = Column(String(255), nullable=True, unique=True)
    numeroActeEngagement = Column(String(100), nullable=False, index=True)
    situationFamiliale = Column(Integer, nullable=False, default=0)
    domaineEtude = Column(String(200), nullable=False)
    domaineRecherche = Column(String(200), nullable=False)
    isConfirmed = Column(Enum('en attente', 'valider', 'annuler'), nullable=False, default='en attente', index=True)

class Attendance(BaseProduction):
    __tablename__ = "attendances"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_uuid = Column(String(36), nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    time_in = Column(String(20), nullable=False)
    time_out = Column(String(20), nullable=True)
    status = Column(String(20), nullable=False, default='present')
    
    work_duration = Column(Integer, nullable=True)
    late_duration = Column(Integer, nullable=True)
    
    notes = Column(String(500), nullable=True)
    device_id = Column(String(50), nullable=True)
    verification_method = Column(String(50), nullable=True)
    sync_status = Column(String(20), nullable=False, default='pending')
    
    timezone = Column(String(50), nullable=False, default='Africa/Lubumbashi')
    
    createdAt = Column(DateTime, name="created_at", default=datetime.now)
    updatedAt = Column(DateTime, name="updated_at", default=datetime.now, onupdate=datetime.now)

class RejectedLog(BaseProduction):
    __tablename__ = "rejected_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(50), nullable=False)
    employee_no = Column(String(50), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    event_type = Column(String(50), nullable=False)
    rejection_reason = Column(String(255), nullable=False)
    raw_data = Column(Text, nullable=True)
    
    timezone = Column(String(50), nullable=False, default='Africa/Lubumbashi')
    
    createdAt = Column(DateTime, name="created_at", default=datetime.now)
    updatedAt = Column(DateTime, name="updated_at", default=datetime.now, onupdate=datetime.now)