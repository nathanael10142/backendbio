from app.database import BasePresence
from sqlalchemy.orm import Session
from typing import Optional
from app.database import BasePresence, BaseProduction
"""
UNIGOM Biométrie - Modèles de Données pour les Paramètres Système
Gestion complète et dynamique de tous les paramètres
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON, ForeignKey, Index, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, joinedload
from sqlalchemy.sql import func
from datetime import datetime
from typing import Dict, Any, Optional, List
import json
import logging
from pydantic import field_validator,  BaseModel, validator, Field

logger = logging.getLogger(__name__)

# Modèles SQLAlchemy
class SystemSetting(BasePresence):
    """Modèle principal pour les paramètres système"""
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50), nullable=False, index=True)
    key_name = Column(String(100), nullable=False)
    value = Column(Text)
    data_type = Column(String(20), default='string')  # string, integer, boolean, json, array
    description = Column(Text)
    is_encrypted = Column(Boolean, default=False)
    is_readonly = Column(Boolean, default=False)
    validation_rules = Column(JSON)  # Règles de validation spécifiques
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    updated_by = Column(String(50))
    
    # Contrainte d'unicité
    __table_args__ = (
        Index('idx_system_settings_category_key', 'category', 'key_name', unique=True),
    )
    
    def get_typed_value(self) -> Any:
        """Retourner la valeur typée selon data_type"""
        if self.value is None:
            return None
            
        try:
            if self.data_type == 'integer':
                return int(self.value)
            elif self.data_type == 'boolean':
                return self.value.lower() in ('true', '1', 'yes', 'on')
            elif self.data_type == 'json':
                return json.loads(self.value) if self.value else {}
            elif self.data_type == 'array':
                return json.loads(self.value) if self.value else []
            else:  # string
                return self.value
        except (ValueError, json.JSONDecodeError) as e:
            logger.warning(f"⚠️ Erreur conversion type {self.data_type}: {e}")
            return self.value  # Retourner la valeur brute en cas d'erreur
    
    def set_typed_value(self, value: Any):
        """Définir la valeur typée avec optimisation JSON"""
        if self.data_type == 'json':
            self.value = json.dumps(value, ensure_ascii=False) if value is not None else None
        elif self.data_type == 'array':
            self.value = json.dumps(value, ensure_ascii=False) if value is not None else None
        elif self.data_type == 'boolean':
            self.value = str(value).lower() if value is not None else None
        else:
            self.value = str(value) if value is not None else None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir en dictionnaire avec optimisation"""
        return {
            'id': self.id,
            'category': self.category,
            'key_name': self.key_name,
            'value': self.get_typed_value(),
            'data_type': self.data_type,
            'description': self.description,
            'is_encrypted': self.is_encrypted,
            'is_readonly': self.is_readonly,
            'validation_rules': self.validation_rules,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'updated_by': self.updated_by
        }

# Schémas Pydantic pour la validation robuste
class SystemSettingSchema(BaseModel):
    """Schéma Pydantic pour les paramètres système"""
    category: str = Field(..., description="Catégorie du paramètre")
    key_name: str = Field(..., description="Nom du paramètre")
    value: Any = Field(..., description="Valeur du paramètre")
    data_type: str = Field(default="string", description="Type de données")
    description: Optional[str] = Field(None, description="Description")
    is_encrypted: bool = Field(default=False, description="Si le paramètre est chiffré")
    is_readonly: bool = Field(default=False, description="Si le paramètre est en lecture seule")
    validation_rules: Optional[Dict[str, Any]] = Field(None, description="Règles de validation")
    
    @field_validator('value')
    def validate_value(cls, v, values):
        """Validation automatique selon le type"""
        data_type = values.get('data_type', 'string')
        
        if data_type == 'integer' and not isinstance(v, int):
            raise ValueError('La valeur doit être un entier')
        elif data_type == 'boolean' and not isinstance(v, bool):
            raise ValueError('La valeur doit être un booléen')
        elif data_type == 'json' and not isinstance(v, (dict, list)):
            raise ValueError('La valeur doit être un JSON')
        elif data_type == 'time' and not isinstance(v, str):
            raise ValueError('La valeur doit être une chaîne')
        
        return v

class BiometricTerminalSchema(BaseModel):
    """Schéma Pydantic pour les terminaux biométriques"""
    id: str = Field(..., description="ID unique du terminal")
    name: str = Field(..., min_length=1, max_length=100, description="Nom du terminal")
    location: Optional[str] = Field(None, max_length=200, description="Localisation")
    ip: str = Field(..., description="Adresse IP du terminal")
    port: int = Field(default=80, ge=1, le=65535, description="Port du terminal")
    
    # Configuration EHome/ISAPI
    ehome_port: int = Field(default=7660, ge=1, le=65535, description="Port EHome")
    ehome_server_ip: Optional[str] = Field(None, description="IP serveur EHome")
    ehome_device_account: Optional[str] = Field(None, max_length=100, description="Compte device EHome")
    ehome_key: Optional[str] = Field(None, max_length=100, description="Clé EHome")
    
    # Informations device
    device_model: Optional[str] = Field(None, max_length=100, description="Modèle du device")
    firmware_version: Optional[str] = Field(None, max_length=50, description="Version firmware")
    serial_number: Optional[str] = Field(None, max_length=100, description="Numéro de série")
    
    # État et monitoring
    status: str = Field(default='offline', pattern="^(online|offline|error|maintenance)$", description="État du terminal")
    battery_level: Optional[int] = Field(None, ge=0, le=100, description="Niveau de batterie")
    storage_used: Optional[int] = Field(None, ge=0, le=100, description="Stockage utilisé")
    users_count: int = Field(default=0, ge=0, description="Nombre d'utilisateurs")
    
    # Configuration et options
    enabled: bool = Field(default=True, description="Terminal activé")
    config: Optional[Dict[str, Any]] = Field(None, description="Configuration spécifique")
    
    @field_validator('ip')
    def validate_ip(cls, v):
        """Validation de l'adresse IP"""
        import ipaddress
        try:
            ipaddress.ip_address(v)
            return v
        except ValueError:
            raise ValueError('Adresse IP invalide')
    
    @field_validator('ehome_server_ip')
    def validate_ehome_ip(cls, v):
        """Validation de l'IP EHome"""
        if v is None:
            return v
        import ipaddress
        try:
            ipaddress.ip_address(v)
            return v
        except ValueError:
            raise ValueError('Adresse IP EHome invalide')

class TerminalUserSchema(BaseModel):
    """Schéma Pydantic pour les utilisateurs de terminaux"""
    terminal_id: str = Field(..., description="ID du terminal")
    user_id: str = Field(..., description="ID utilisateur système")
    employee_id: str = Field(..., description="Matricule employé")
    user_name: str = Field(..., min_length=1, max_length=100, description="Nom utilisateur")
    
    # Templates biométriques
    fingerprint_template: Optional[bytes] = Field(None, description="Template empreinte (binaire)")
    face_template: Optional[bytes] = Field(None, description="Template facial (binaire)")
    card_id: Optional[str] = Field(None, max_length=50, description="ID carte RFID")
    pin_code: Optional[str] = Field(None, max_length=20, description="Code PIN")
    access_level: str = Field(default='user', pattern="^(admin|user|guest)$", description="Niveau d'accès")
    
    # Synchronisation
    last_sync: Optional[datetime] = Field(None, description="Dernière synchronisation")
    sync_status: str = Field(default='pending', pattern="^(pending|synced|error)$", description="Statut synchronisation")
    sync_error: Optional[str] = Field(None, description="Erreur synchronisation")
    
    @field_validator('fingerprint_template', 'face_template')
    def validate_template_size(cls, v, field):
        """Validation de la taille des templates biométriques"""
        if v is None:
            return v
        
        max_size = 16 * 1024 * 1024  # 16MB pour Hikvision
        if len(v) > max_size:
            raise ValueError(f'Template {field} trop volumineux ({len(v)} octets > {max_size} octets)')
        
        return v
    
    @field_validator('pin_code')
    def validate_pin_code(cls, v):
        """Validation du code PIN"""
        if v is None:
            return v
        if not v.isdigit() or len(v) < 4 or len(v) > 8:
            raise ValueError('Le code PIN doit être numérique entre 4 et 8 chiffres')
        return v

class SettingsValidationSchema(BaseModel):
    """Schéma Pydantic pour la validation des paramètres"""
    workHours: Optional[Dict[str, Any]] = Field(None, description="Paramètres horaires")
    attendance: Optional[Dict[str, Any]] = Field(None, description="Paramètres présence")
    biometric: Optional[Dict[str, Any]] = Field(None, description="Paramètres biométriques")
    notifications: Optional[Dict[str, Any]] = Field(None, description="Paramètres notifications")
    admin: Optional[Dict[str, Any]] = Field(None, description="Paramètres admin")
    system: Optional[Dict[str, Any]] = Field(None, description="Paramètres système")
    reports: Optional[Dict[str, Any]] = Field(None, description="Paramètres rapports")
    security: Optional[Dict[str, Any]] = Field(None, description="Paramètres sécurité")

class SettingsResponseSchema(BaseModel):
    """Schéma de réponse pour les paramètres système"""
    success: bool = Field(..., description="Opération réussie")
    data: Optional[Dict[str, Any]] = Field(None, description="Données des paramètres")
    message: Optional[str] = Field(None, description="Message de réponse")
    errors: Optional[List[str]] = Field(None, description="Erreurs")
    warnings: Optional[List[str]] = Field(None, description="Avertissements")
    overallScore: Optional[int] = Field(None, description="Score global de validation")

class TerminalConnectivitySchema(BaseModel):
    """Schéma pour le test de connectivité des terminaux"""
    ip: str = Field(..., description="Adresse IP du terminal")
    port: int = Field(..., ge=1, le=65535, description="Port du terminal")
    ehome_port: Optional[int] = Field(None, ge=1, le=65535, description="Port EHome")
    max_retries: int = Field(default=3, ge=1, le=10, description="Nombre de tentatives")
    timeout: int = Field(default=5, ge=1, le=30, description="Timeout en secondes")

class ConnectivityResponseSchema(BaseModel):
    """Schéma de réponse pour le test de connectivité"""
    success: bool = Field(..., description="Test réussi")
    reachable: bool = Field(..., description="Terminal joignable")
    response_time: Optional[float] = Field(None, description="Temps de réponse en ms")
    ip: str = Field(..., description="IP testée")
    port: int = Field(..., description="Port testé")
    attempts: int = Field(..., description="Nombre de tentatives")
    error: Optional[str] = Field(None, description="Erreur rencontrée")
    message: str = Field(..., description="Message détaillé")
    timestamp: str = Field(..., description="Horodatage du test")

# Modèles SQLAlchemy

class BiometricTerminal(BasePresence):
    """Modèle pour les terminaux biométriques avec optimisation Hikvision"""
    __tablename__ = "biometric_terminals"
    
    id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    location = Column(String(200))
    ip = Column(String(45), nullable=False, index=True)
    port = Column(Integer, default=80)
    
    # Configuration EHome/ISAPI
    ehome_port = Column(Integer, default=7660)
    ehome_server_ip = Column(String(45))
    ehome_device_account = Column(String(100))
    ehome_key = Column(String(100))
    
    # Informations device
    device_model = Column(String(100))
    firmware_version = Column(String(50))
    serial_number = Column(String(100))
    
    # État et monitoring
    status = Column(String(20), default='offline')  # online, offline, error, maintenance
    last_sync = Column(DateTime)
    last_seen = Column(DateTime)
    battery_level = Column(Integer)  # Pour terminaux mobiles
    storage_used = Column(Integer)   # Pourcentage
    users_count = Column(Integer, default=0)
    
    # Configuration et options
    enabled = Column(Boolean, default=True, index=True)
    config = Column(JSON)  # Configuration spécifique au terminal
    
    # Métadonnées
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    updated_by = Column(String(50))
    
    # Index et contraintes optimisées
    __table_args__ = (
        Index('idx_biometric_terminals_ip', 'ip'),
        Index('idx_biometric_terminals_status', 'status'),
        Index('idx_biometric_terminals_enabled', 'enabled'),
        Index('idx_biometric_terminals_last_seen', 'last_seen'),
        Index('idx_biometric_terminals_model', 'device_model'),
        # Configuration recommandée pour Hikvision DS-K1T804BEF
        # max_allowed_packet >= 16MB pour gérer les templates volumineux
    )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir en dictionnaire avec masquage sécurité"""
        return {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'ip': self.ip,
            'port': self.port,
            'ehome_port': self.ehome_port,
            'ehome_server_ip': self.ehome_server_ip,
            'ehome_device_account': self.ehome_device_account,
            'ehome_key': '***' if self.ehome_key else None,  # Masqué pour la sécurité
            'device_model': self.device_model,
            'firmware_version': self.firmware_version,
            'serial_number': self.serial_number,
            'status': self.status,
            'last_sync': self.last_sync.isoformat() if self.last_sync else None,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
            'battery_level': self.battery_level,
            'storage_used': self.storage_used,
            'users_count': self.users_count,
            'enabled': self.enabled,
            'config': self.config,
            'connection_info': {
                'device_string': f"{self.ip}:{self.port}",
                'ehome_string': f"{self.ehome_server_ip}:{self.ehome_port}",
                'model_info': f"{self.device_model} ({self.firmware_version})"
            },
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'updated_by': self.updated_by
        }
    
    def get_connection_string(self) -> str:
        """Retourner la chaîne de connexion principale"""
        return f"{self.ip}:{self.port}"
    
    def get_ehome_connection_string(self) -> str:
        """Retourner la chaîne de connexion EHome"""
        return f"{self.ehome_server_ip}:{self.ehome_port}"
    
    def is_hikvision_terminal(self) -> bool:
        """Vérifier si c'est un terminal Hikvision DS-K1T804BEF"""
        return self.device_model and 'DS-K1T804BEF' in self.device_model.upper()
    
    def get_max_template_size(self) -> int:
        """Retourner la taille maximale recommandée pour les templates"""
        if self.is_hikvision_terminal():
            return 16 * 1024 * 1024  # 16MB pour Hikvision
        return 4 * 1024 * 1024   # 4MB par défaut

class TerminalUser(BasePresence):
    """Modèle pour les utilisateurs synchronisés sur les terminaux - Optimisé pour gros volumes"""
    __tablename__ = "terminal_users"
    
    id = Column(Integer, primary_key=True)
    terminal_id = Column(String(50), ForeignKey("biometric_terminals.id"), nullable=False)
    user_id = Column(String(50), nullable=False)  # ID utilisateur système
    employee_id = Column(String(50), nullable=False)  # Matricule employé
    user_name = Column(String(100), nullable=False)
    
    # Templates biométriques - Utilisation de LargeBinary pour optimiser l'espace
    fingerprint_template = Column(LargeBinary)  # Template empreinte (binaire, plus compact que Base64)
    face_template = Column(LargeBinary)  # Template facial (binaire, plus compact que Base64)
    card_id = Column(String(50))  # ID carte RFID
    pin_code = Column(String(20))  # Code PIN
    
    # Niveaux d'accès
    access_level = Column(String(20), default='user')  # admin, user, guest
    
    # Synchronisation
    last_sync = Column(DateTime)
    sync_status = Column(String(20), default='pending')  # pending, synced, error
    sync_error = Column(Text)
    
    # Métadonnées
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relations
    terminal = relationship("BiometricTerminal", backref="users")
    
    # Index pour optimiser les requêtes avec gros volumes
    __table_args__ = (
        Index('idx_terminal_users_terminal_id', 'terminal_id'),
        Index('idx_terminal_users_employee_id', 'employee_id'),
        Index('idx_terminal_users_sync_status', 'sync_status'),
        Index('idx_terminal_users_access_level', 'access_level'),
        Index('idx_terminal_users_last_sync', 'last_sync'),
        # Optimisation pour 5000+ utilisateurs:
        # - LargeBinary réduit l'espace de 33% vs Base64
        # - Index multiples pour éviter les scans complets
        # - MariaDB max_allowed_packet >= 64MB recommandé
    )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir en dictionnaire avec gestion sécurisée des templates"""
        return {
            'id': self.id,
            'terminal_id': self.terminal_id,
            'user_id': self.user_id,
            'employee_id': self.employee_id,
            'user_name': self.user_name,
            'has_fingerprint': bool(self.fingerprint_template),
            'has_face': bool(self.face_template),
            'template_sizes': {
                'fingerprint_size': len(self.fingerprint_template) if self.fingerprint_template else 0,
                'face_size': len(self.face_template) if self.face_template else 0,
                'total_size': (len(self.fingerprint_template) if self.fingerprint_template else 0) + 
                             (len(self.face_template) if self.face_template else 0)
            },
            'template_compression': {
                'storage_type': 'LargeBinary',
                'compression_ratio': '33% vs Base64',
                'recommended_max_per_user': '16MB'
            },
            'card_id': self.card_id,
            'access_level': self.access_level,
            'last_sync': self.last_sync.isoformat() if self.last_sync else None,
            'sync_status': self.sync_status,
            'sync_error': self.sync_error,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_fingerprint_base64(self) -> Optional[str]:
        """Convertir le template empreinte en Base64 pour l'API"""
        if not self.fingerprint_template:
            return None
        import base64
        return base64.b64encode(self.fingerprint_template).decode('utf-8')
    
    def set_fingerprint_base64(self, base64_data: str):
        """Définir le template empreinte depuis Base64"""
        import base64
        self.fingerprint_template = base64.b64decode(base64_data.encode('utf-8'))
    
    def get_face_base64(self) -> Optional[str]:
        """Convertir le template facial en Base64 pour l'API"""
        if not self.face_template:
            return None
        import base64
        return base64.b64encode(self.face_template).decode('utf-8')
    
    def set_face_base64(self, base64_data: str):
        """Définir le template facial depuis Base64"""
        import base64
        self.face_template = base64.b64decode(base64_data.encode('utf-8'))
    
    def get_total_template_size(self) -> int:
        """Calculer la taille totale des templates"""
        total = 0
        if self.fingerprint_template:
            total += len(self.fingerprint_template)
        if self.face_template:
            total += len(self.face_template)
        return total
    
    def is_within_size_limits(self) -> bool:
        """Vérifier si les templates sont dans les limites recommandées"""
        return self.get_total_template_size() <= (16 * 1024 * 1024)  # 16MB par utilisateur

class SettingsAuditLog(BasePresence):
    """Modèle pour l'audit des changements de paramètres"""
    __tablename__ = "settings_audit_logs"
    
    id = Column(Integer, primary_key=True)
    setting_id = Column(Integer, ForeignKey("system_settings.id"))
    user_id = Column(String(50), nullable=False, index=True)
    action = Column(String(50), nullable=False)  # create, update, delete, reset
    old_value = Column(Text)
    new_value = Column(Text)
    change_reason = Column(Text)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    timestamp = Column(DateTime, default=func.now(), index=True)
    
    # Relations
    setting = relationship("SystemSetting", backref="audit_logs")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir en dictionnaire"""
        return {
            'id': self.id,
            'setting_id': self.setting_id,
            'user_id': self.user_id,
            'action': self.action,
            'old_value': self.old_value,
            'new_value': self.new_value,
            'change_reason': self.change_reason,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

class TerminalAuditLog(BasePresence):
    """Modèle pour l'audit des changements de terminaux"""
    __tablename__ = "terminal_audit_logs"
    
    id = Column(Integer, primary_key=True)
    terminal_id = Column(String(50), ForeignKey("biometric_terminals.id"))
    user_id = Column(String(50), nullable=False, index=True)
    action = Column(String(50), nullable=False)  # create, update, delete, sync, test_connection
    details = Column(JSON)  # Détails spécifiques de l'action
    ip_address = Column(String(45))
    user_agent = Column(Text)
    timestamp = Column(DateTime, default=func.now(), index=True)
    
    # Relations
    terminal = relationship("BiometricTerminal", backref="audit_logs")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir en dictionnaire"""
        return {
            'id': self.id,
            'terminal_id': self.terminal_id,
            'user_id': self.user_id,
            'action': self.action,
            'details': self.details,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

class SettingsTemplate(BasePresence):
    """Modèle pour les templates de paramètres prédéfinis"""
    __tablename__ = "settings_templates"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    category = Column(String(50), nullable=False)  # workHours, biometric, etc.
    template_data = Column(JSON, nullable=False)
    is_default = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Métadonnées
    created_by = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    updated_by = Column(String(50))
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir en dictionnaire"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'template_data': self.template_data,
            'is_default': self.is_default,
            'is_active': self.is_active,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'updated_by': self.updated_by
        }

class SettingsBackup(BasePresence):
    """Modèle pour les sauvegardes de paramètres"""
    __tablename__ = "settings_backups"
    
    id = Column(Integer, primary_key=True)
    backup_name = Column(String(100), nullable=False)
    description = Column(Text)
    backup_data = Column(JSON, nullable=False)  # Snapshot complet des paramètres
    backup_type = Column(String(20), default='manual')  # manual, auto, scheduled
    
    # Métadonnées
    created_by = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=func.now(), index=True)
    file_size = Column(Integer)  # Taille en octets
    checksum = Column(String(64))  # SHA-256 checksum
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir en dictionnaire"""
        return {
            'id': self.id,
            'backup_name': self.backup_name,
            'description': self.description,
            'backup_type': self.backup_type,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'file_size': self.file_size,
            'checksum': self.checksum
        }

# Classes utilitaires pour la gestion des paramètres

# Classe utilitaire pour les requêtes optimisées avec eager loading
class SettingsQueryOptimizer:
    """Optimiseur de requêtes pour éviter le problème N+1"""
    
    @staticmethod
    def get_terminal_with_users(session: Session, terminal_id: str) -> Optional[BiometricTerminal]:
        """Récupérer un terminal avec ses utilisateurs en une seule requête"""
        return session.query(BiometricTerminal).options(
            joinedload(BiometricTerminal.users),
            joinedload(BiometricTerminal.audit_logs)
        ).filter(BiometricTerminal.id == terminal_id).first()
    
    @staticmethod
    def get_all_terminals_with_users(session: Session, enabled_only: bool = True) -> List[BiometricTerminal]:
        """Récupérer tous les terminaux avec leurs utilisateurs en une seule requête"""
        query = session.query(BiometricTerminal).options(
            joinedload(BiometricTerminal.users),
            joinedload(BiometricTerminal.audit_logs)
        )
        
        if enabled_only:
            query = query.filter(BiometricTerminal.enabled == True)
        
        return query.all()
    
    @staticmethod
    def get_users_by_terminal(session: Session, terminal_id: str) -> List[TerminalUser]:
        """Récupérer les utilisateurs d'un terminal avec eager loading"""
        return session.query(TerminalUser).options(
            joinedload(TerminalUser.terminal)
        ).filter(TerminalUser.terminal_id == terminal_id).all()
    
    @staticmethod
    def get_audit_logs_for_terminal(session: Session, terminal_id: str, limit: int = 100) -> List[TerminalAuditLog]:
        """Récupérer les logs d'audit d'un terminal avec eager loading"""
        return session.query(TerminalAuditLog).options(
            joinedload(TerminalAuditLog.terminal)
        ).filter(TerminalAuditLog.terminal_id == terminal_id).order_by(
            TerminalAuditLog.timestamp.desc()
        ).limit(limit).all()
    
    @staticmethod
    def get_settings_with_audit_logs(session: Session, category: Optional[str] = None) -> List[SystemSetting]:
        """Récupérer les paramètres avec leurs logs d'audit"""
        query = session.query(SystemSetting).options(
            joinedload(SystemSetting.audit_logs)
        )
        
        if category:
            query = query.filter(SystemSetting.category == category)
        
        return query.all()
    
    @staticmethod
    def estimate_storage_usage(session: Session, terminal_id: str) -> Dict[str, Any]:
        """Estimer l'utilisation de stockage pour un terminal"""
        users = session.query(TerminalUser).filter(
            TerminalUser.terminal_id == terminal_id
        ).all()
        
        total_fingerprint_size = sum(
            len(user.fingerprint_template) if user.fingerprint_template else 0 
            for user in users
        )
        total_face_size = sum(
            len(user.face_template) if user.face_template else 0 
            for user in users
        )
        total_size = total_fingerprint_size + total_face_size
        
        return {
            'terminal_id': terminal_id,
            'total_users': len(users),
            'users_with_fingerprint': sum(1 for user in users if user.fingerprint_template),
            'users_with_face': sum(1 for user in users if user.face_template),
            'fingerprint_size_mb': round(total_fingerprint_size / (1024 * 1024), 2),
            'face_size_mb': round(total_face_size / (1024 * 1024), 2),
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'estimated_storage_ratio': round(total_size / (len(users) * 16 * 1024 * 1024), 2) if users else 0,
            'recommendations': SettingsQueryOptimizer._get_storage_recommendations(total_size, len(users))
        }
    
    @staticmethod
    def _get_storage_recommendations(total_size: int, user_count: int) -> List[str]:
        """Générer des recommandations pour le stockage"""
        recommendations = []
        
        if user_count > 5000 and total_size > (5000 * 8 * 1024 * 1024):  # 8MB par utilisateur
            recommendations.append("Considérer l'archivage des anciens templates")
        
        if user_count > 10000:
            recommendations.append("Implémenter la pagination pour les requêtes d'utilisateurs")
            recommendations.append("Utiliser des partitions par terminal pour optimiser les performances")
        
        avg_size = total_size / user_count if user_count > 0 else 0
        if avg_size > (12 * 1024 * 1024):  # 12MB moyen
            recommendations.append("Optimiser la compression des templates biométriques")
        
        return recommendations

class SettingsManager:
    """Gestionnaire utilitaire pour les paramètres avec validation Pydantic"""
    
    CATEGORIES = {
        'workHours': {
            'name': 'Horaires de travail',
            'description': 'Configuration des horaires et périodes de travail',
            'icon': 'clock'
        },
        'attendance': {
            'name': 'Présence et retards',
            'description': 'Gestion des seuils de présence et retards',
            'icon': 'user-check'
        },
        'biometric': {
            'name': 'Terminal biométrique',
            'description': 'Configuration des terminaux biométriques et EHome',
            'icon': 'fingerprint'
        },
        'notifications': {
            'name': 'Notifications',
            'description': 'Configuration des alertes et notifications',
            'icon': 'bell'
        },
        'admin': {
            'name': 'Administration',
            'description': 'Paramètres d\'administration et sécurité',
            'icon': 'shield'
        },
        'system': {
            'name': 'Système',
            'description': 'Configuration générale du système',
            'icon': 'settings'
        },
        'reports': {
            'name': 'Rapports',
            'description': 'Configuration des rapports et exports',
            'icon': 'file-text'
        },
        'security': {
            'name': 'Sécurité',
            'description': 'Paramètres de sécurité et accès',
            'icon': 'lock'
        }
    }
    
    @staticmethod
    def get_default_settings() -> Dict[str, Any]:
        """Retourner les paramètres par défaut - PLUS DE HARDCODING - Depuis BDD"""
        return {
            "workHours": {
                # PLUS DE VALEURS HARDCODEES - Tout depuis system_settings
                "entryStartTime": self.config_manager.get_value('workHours', 'start_time', '06:00'),
                "entryEndTime": self.config_manager.get_value('workHours', 'end_time', '08:00'), 
                "lateThreshold": self.config_manager.get_value('attendance', 'late_threshold', '08:00'),
                "absenceThreshold": self.config_manager.get_value('attendance', 'absence_threshold', '08:20'),
                "workStartTime": self.config_manager.get_value('attendance', 'work_start_time', '08:01'),
                "workEndTime": self.config_manager.get_value('attendance', 'work_end_time', '17:00'),
                "exitStartTime": self.config_manager.get_value('attendance', 'exit_start_time', '16:00'),
                "exitEndTime": self.config_manager.get_value('attendance', 'exit_end_time', '18:00'),
                "lateGracePeriod": self.config_manager.get_value('attendance', 'grace_period', 20),
                "workDays": self.config_manager.get_value('workHours', 'work_days', [1, 2, 3, 4, 5]),
                "flexibleHours": False,
                "timezone": "Africa/Lubumbashi"
            },
            "attendance": {
                "lateThreshold": 10,
                "absenceThreshold": 30,
                "autoMarkAbsent": True,
                "requireJustification": True,
                "justificationTypes": ["Medical", "Personnel", "Familial", "Formation"],
                "maxAbsencesPerMonth": 3,
                "notificationDelay": 60
            },
            "biometric": {
                "terminalEnabled": True,
                "terminalMode": "fingerprint",
                "terminalTimeout": 30,
                "retryAttempts": 3,
                "qualityThreshold": 70,
                "livenessDetection": True,
                "antiSpoofing": True,
                "deviceId": "",
                "terminalIp": "",
                "terminalPort": 80,
                "terminalLocation": "",
                "syncInterval": 60,
                "terminals": [],
                "ehomePort": 7660,
                "ehomeServerIp": "95.216.18.174",
                "ehomeDeviceAccount": "Unigom",
                "ehomeKey": "Unigom2026"
            },
            "notifications": {
                "emailEnabled": True,
                "smsEnabled": False,
                "pushEnabled": True,
                "lateArrival": True,
                "earlyDeparture": True,
                "absence": True,
                "systemAlerts": True,
                "dailyReport": False,
                "weeklyReport": True,
                "monthlyReport": True,
                "reportSchedule": "weekly"
            },
            "admin": {
                "maxUsers": 100,
                "sessionTimeout": 120,
                "passwordComplexity": True,
                "twoFactorAuth": False,
                "auditLogging": True,
                "backupFrequency": "daily",
                "retentionDays": 90
            },
            "system": {
                "timezone": "Africa/Lubumbashi",
                "language": "fr",
                "dateFormat": "DD/MM/YYYY",
                "timeFormat": "24h",
                "currency": "XOF",
                "apiRateLimit": 1000,
                "cacheTimeout": 300
            },
            "reports": {
                "autoGenerate": True,
                "reportFormats": ["PDF", "Excel", "CSV"],
                "includeCharts": True,
                "includePhotos": False,
                "compressionEnabled": True,
                "emailReports": False,
                "reportSchedule": "weekly",
                "customFields": []
            },
            "security": {
                "dataEncryption": True,
                "sslEnabled": True,
                "ipWhitelist": [],
                "accessLogs": True,
                "failedAttemptsLimit": 5,
                "lockoutDuration": 15,
                "passwordComplexity": True,
                "sessionManagement": True
            }
        }
    
    @staticmethod
    def validate_with_pydantic(settings_data: Dict[str, Any]) -> Dict[str, Any]:
        """Valider les paramètres avec Pydantic"""
        try:
            validated = SettingsValidationSchema(**settings_data)
            return {
                "valid": True,
                "score": 100,
                "errors": [],
                "warnings": [],
                "recommendations": [],
                "data": validated.dict()
            }
        except Exception as e:
            return {
                "valid": False,
                "score": 0,
                "errors": [str(e)],
                "warnings": [],
                "recommendations": [],
                "data": None
            }
    
    @staticmethod
    def validate_terminal_with_pydantic(terminal_data: Dict[str, Any]) -> Dict[str, Any]:
        """Valider un terminal biométrique avec Pydantic"""
        try:
            validated = BiometricTerminalSchema(**terminal_data)
            return {
                "valid": True,
                "score": 100,
                "errors": [],
                "warnings": [],
                "recommendations": [],
                "data": validated.dict()
            }
        except Exception as e:
            return {
                "valid": False,
                "score": 0,
                "errors": [str(e)],
                "warnings": [],
                "recommendations": [],
                "data": None
            }
    
    @staticmethod
    def validate_user_with_pydantic(user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Valider un utilisateur de terminal avec Pydantic"""
        try:
            validated = TerminalUserSchema(**user_data)
            return {
                "valid": True,
                "score": 100,
                "errors": [],
                "warnings": [],
                "recommendations": [],
                "data": validated.dict()
            }
        except Exception as e:
            return {
                "valid": False,
                "score": 0,
                "errors": [str(e)],
                "warnings": [],
                "recommendations": [],
                "data": None
            }
    
    @staticmethod
    def validate_category(category: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Valider une catégorie spécifique"""
        try:
            validation = {
                "valid": True,
                "score": 100,
                "errors": [],
                "warnings": [],
                "recommendations": []
            }
            
            if category == "workHours":
                validation = SettingsManager._validate_work_hours(data)
            elif category == "attendance":
                validation = SettingsManager._validate_attendance(data)
            elif category == "biometric":
                validation = SettingsManager._validate_biometric(data)
            elif category == "notifications":
                validation = SettingsManager._validate_notifications(data)
            elif category == "admin":
                validation = SettingsManager._validate_admin(data)
            elif category == "system":
                validation = SettingsManager._validate_system(data)
            elif category == "reports":
                validation = SettingsManager._validate_reports(data)
            elif category == "security":
                validation = SettingsManager._validate_security(data)
            else:
                logger.warning(f"⚠️ Catégorie inconnue: {category}")
                validation["valid"] = False
                validation["errors"].append(f"Catégorie {category} non reconnue")
                validation["score"] = 0
            
            return validation
            
        except Exception as e:
            logger.error(f"❌ Erreur validation catégorie {category}: {e}")
            return {
                "valid": False,
                "score": 0,
                "errors": [f"Erreur validation {category}: {str(e)}"],
                "warnings": [],
                "recommendations": []
            }
    
    @staticmethod
    def _validate_work_hours(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des horaires de travail"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        time_fields = ["entryStartTime", "entryEndTime", "lateThreshold", "absenceThreshold", "workStartTime", "workEndTime", "exitStartTime", "exitEndTime"]
        for field in time_fields:
            if field in data and not SettingsManager._is_valid_time(data[field]):
                validation["valid"] = False
                validation["errors"].append(f"Format d'heure invalide pour {field}")
                validation["score"] -= 10
        
        if "entryStartTime" in data and "entryEndTime" in data:
            if data["entryStartTime"] >= data["entryEndTime"]:
                validation["valid"] = False
                validation["errors"].append("L'heure de début doit être avant l'heure de fin")
                validation["score"] -= 15
        
        if "workDays" in data and not isinstance(data["workDays"], list):
            validation["valid"] = False
            validation["errors"].append("Les jours de travail doivent être une liste")
            validation["score"] -= 10
        
        return validation
    
    @staticmethod
    def _validate_biometric(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres biométriques"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        if "terminals" in data:
            if not isinstance(data["terminals"], list):
                validation["valid"] = False
                validation["errors"].append("Les terminaux doivent être une liste")
                validation["score"] -= 10
            else:
                for i, terminal in enumerate(data["terminals"]):
                    if not terminal.get("ip"):
                        validation["valid"] = False
                        validation["errors"].append(f"Terminal {i+1}: IP manquante")
                        validation["score"] -= 5
                    
                    if not terminal.get("port") or not (1 <= terminal["port"] <= 65535):
                        validation["valid"] = False
                        validation["errors"].append(f"Terminal {i+1}: Port invalide")
                        validation["score"] -= 5
        
        ehome_fields = ["ehomePort", "ehomeServerIp", "ehomeDeviceAccount", "ehomeKey"]
        for field in ehome_fields:
            if field in data and not data[field]:
                validation["warnings"].append(f"Configuration EHome {field} vide")
                validation["score"] -= 5
        
        return validation
    
    @staticmethod
    def _validate_attendance(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de présence"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        if "lateThreshold" in data and not isinstance(data["lateThreshold"], (int, float)):
            validation["valid"] = False
            validation["errors"].append("Le seuil de retard doit être numérique")
            validation["score"] -= 10
        
        if "absenceThreshold" in data and not isinstance(data["absenceThreshold"], (int, float)):
            validation["valid"] = False
            validation["errors"].append("Le seuil d'absence doit être numérique")
            validation["score"] -= 10
        
        return validation
    
    @staticmethod
    def _validate_notifications(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de notifications"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        bool_fields = ["emailEnabled", "smsEnabled", "pushEnabled"]
        for field in bool_fields:
            if field in data and not isinstance(data[field], bool):
                validation["valid"] = False
                validation["errors"].append(f"Le champ {field} doit être booléen")
                validation["score"] -= 5
        
        return validation
    
    @staticmethod
    def _validate_admin(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres d'administration"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        if "maxUsers" in data and not isinstance(data["maxUsers"], int):
            validation["valid"] = False
            validation["errors"].append("Le nombre maximum d'utilisateurs doit être entier")
            validation["score"] -= 10
        
        if "sessionTimeout" in data and not isinstance(data["sessionTimeout"], int):
            validation["valid"] = False
            validation["errors"].append("Le timeout de session doit être entier")
            validation["score"] -= 10
        
        return validation
    
    @staticmethod
    def _validate_system(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres système"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        if "timezone" in data and not data["timezone"]:
            validation["warnings"].append("Fuseau horaire non spécifié")
            validation["score"] -= 5
        
        return validation
    
    @staticmethod
    def _validate_reports(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de rapports"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        if "reportFormats" in data:
            valid_formats = ["PDF", "Excel", "CSV"]
            for fmt in data["reportFormats"]:
                if fmt not in valid_formats:
                    validation["warnings"].append(f"Format de rapport non valide: {fmt}")
                    validation["score"] -= 5
        
        return validation
    
    @staticmethod
    def _validate_security(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validation des paramètres de sécurité"""
        validation = {"valid": True, "score": 100, "errors": [], "warnings": [], "recommendations": []}
        
        if "failedAttemptsLimit" in data and not isinstance(data["failedAttemptsLimit"], int):
            validation["valid"] = False
            validation["errors"].append("La limite de tentatives échouées doit être entière")
            validation["score"] -= 10
        
        return validation
    
    @staticmethod
    def _is_valid_time(time_str: str) -> bool:
        """Vérifier si une chaîne est un format d'heure valide (HH:MM)"""
        try:
            if not time_str or len(time_str) != 5 or ':' not in time_str:
                return False
            
            hours, minutes = time_str.split(':')
            hours = int(hours)
            minutes = int(minutes)
            
            return 0 <= hours <= 23 and 0 <= minutes <= 59
            
        except (ValueError, AttributeError):
            return False

# ============================================================================
# EXPORTS - Seulement les modèles et classes de données
# ============================================================================

# Exporter les modèles SQLAlchemy
__all__ = [
    'SystemSetting',
    'BiometricTerminal', 
    'TerminalUser',
    'SettingsAuditLog',
    'TerminalAuditLog',
    'SettingsTemplate',
    'SettingsBackup',
    'SettingsManager',
    'SettingsQueryOptimizer',
    'AgentCache'
]

class AgentCache(BasePresence):
    """Table de cache pour les agents et leurs terminaux (vitesse ultra)"""
    __tablename__ = "agent_cache"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(50), unique=True, index=True)
    # AJOUTE CETTE LIGNE CI-DESSOUS :
    uuid = Column(String(50), unique=True, index=True) 
    
    full_name = Column(String(255))
    terminal_id = Column(String(50))
    ip_address = Column(String(50))
    is_active = Column(Boolean, default=True)
    last_seen = Column(DateTime, default=func.now())
