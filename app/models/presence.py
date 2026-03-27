from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.sql import func
from datetime import datetime
from app.database import BasePresence

class Employee(BasePresence):
    __tablename__ = "employees"
    
    id = Column(String(36), primary_key=True)  # UUID
    matricule = Column(String(20), nullable=False, index=True)
    nom = Column(String(255), nullable=False)
    postnom = Column(String(255), nullable=True)
    prenom = Column(String(255), nullable=True)
    sexe = Column(String(10), nullable=False)  # enum('M','F','Autres')
    dateNaissance = Column(String(50), nullable=False)  # date
    lieuNaissance = Column(String(255), nullable=False)
    nationalite = Column(String(255), nullable=True, default='Congolaise')
    provinceOrigine = Column(String(255), nullable=False)
    villeResidence = Column(String(255), nullable=False)
    adresseComplete = Column(Text, nullable=False)
    telephone = Column(String(255), nullable=True)
    email = Column(String(255), nullable=False)
    etatCivil = Column(String(50), nullable=True)  # enum
    photo = Column(String(255), nullable=True)
    statut = Column(String(50), nullable=True, default='actif')  # enum
    posteId = Column(Integer, nullable=False)
    gradeId = Column(Integer, nullable=False)
    categorieId = Column(Integer, nullable=False)
    affectationId = Column(Integer, nullable=False)
    chefId = Column(String(36), nullable=True)
    situationAdministrative = Column(String(50), nullable=True, default='permanent')  # enum
    typeAgent = Column(String(50), nullable=True, default='temps plein')  # enum
    dateEmbauche = Column(String(50), nullable=True)  # date
    numCnas = Column(String(255), nullable=True)
    numeroActeEngagement = Column(String(100), nullable=False)
    situationFamiliale = Column(Integer, nullable=False, default=0)
    domaineEtude = Column(String(200), nullable=False)
    domaineRecherche = Column(String(200), nullable=False)
    isConfirmed = Column(String(50), nullable=False, default='en attente')  # enum
    is_active = Column(Integer, nullable=False, default=0)  # Converti en int
    
    # Colonnes de timestamp
    createdAt = Column("created_at", DateTime, nullable=False)
    updatedAt = Column("updated_at", DateTime, nullable=False)
    
    # Propriétés calculées pour la compatibilité avec l'API existante
    @property
    def name(self):
        """Nom complet (nom + prenom + postnom)"""
        parts = [self.nom]
        if self.prenom:
            parts.append(self.prenom)
        if self.postnom:
            parts.append(self.postnom)
        return " ".join(parts)
    
    @property
    def department(self):
        """Retourne l'affectationId comme département (compatibilité)"""
        return str(self.affectationId) if self.affectationId else ""
    
    @property
    def position(self):
        """Retourne le posteId comme position (compatibilité)"""
        return str(self.posteId) if self.posteId else ""
    
    @property
    def biometric_id(self):
        """Retourne le matricule comme ID biométrique"""
        return self.matricule
    
    @property
    def is_active_bool(self):
        """Retourne is_active comme booléen pour compatibilité"""
        return bool(self.is_active)

class Admin(BasePresence):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), nullable=False, unique=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    failed_attempts = Column(Integer, nullable=False, default=0)
    locked_until = Column(DateTime, nullable=True)
    
    # Correction explicite des noms de colonnes pour correspondre à la table SQLite
    createdAt = Column("created_at", DateTime, nullable=False, default=datetime.now)
    last_login = Column(DateTime, nullable=True)