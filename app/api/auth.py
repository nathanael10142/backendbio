from datetime import datetime, timedelta
from typing import Optional
import hashlib
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.database import get_presence_db
from app.models.presence import Admin
from app.services.config_manager import get_config_manager

# Password hashing
def simple_hash(password: str) -> str:
    """Hash simple avec SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_hash(plain_password: str, hashed_password: str) -> bool:
    """Verify SHA-256 hash"""
    return simple_hash(plain_password) == hashed_password

# JWT Token
security = HTTPBearer()

class AuthService:
    def __init__(self, db: Session = None):
        # Utiliser ConfigManager pour la configuration JWT
        self.config_manager = get_config_manager(db) if db else None
        self.secret_key = self.config_manager.get_value('system', 'jwt_secret_key', 'unigom_default_secret_2024') if self.config_manager else 'unigom_default_secret_2024'
        self.algorithm = self.config_manager.get_value('system', 'jwt_algorithm', 'HS256') if self.config_manager else 'HS256'
        self.expire_minutes = self.config_manager.get_value('system', 'jwt_expire_minutes', 1440) if self.config_manager else 1440
        
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return verify_hash(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash password"""
        return simple_hash(password)
    
    def authenticate_admin(self, db: Session, username: str, password: str) -> Optional[Admin]:
        """Authenticate admin user"""
        admin = db.query(Admin).filter(Admin.username == username).first()
        
        if not admin:
            return None
            
        if not admin.is_active:
            return None
            
        # Check if account is locked
        if admin.locked_until and admin.locked_until > datetime.now():
            return None
            
        # Verify password
        if not self.verify_password(password, admin.hashed_password):
            # Increment failed attempts
            admin.failed_attempts += 1
            
            # Lock account if max attempts reached
            max_attempts = self.config_manager.get_value('system', 'max_failed_attempts', 5) if self.config_manager else 5
            lockout_minutes = self.config_manager.get_value('system', 'lockout_minutes', 30) if self.config_manager else 30
            
            if admin.failed_attempts >= max_attempts:
                admin.locked_until = datetime.now() + timedelta(minutes=lockout_minutes)
            
            db.commit()
            return None
        
        # Reset failed attempts on successful login
        admin.failed_attempts = 0
        admin.locked_until = None
        # admin.last_login = datetime.now()  # Temporairement désactivé pour éviter le problème d'écriture SQLite
        db.commit()
        
        return admin
    
    def authenticate_employee(self, db: Session, username: str, password: str):
        """Authenticate employee user"""
        # Pour l'instant, retourner None pour forcer l'authentification admin
        return None
    
    def create_access_token(self, data: dict) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.expire_minutes)
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None

# Global auth service instance - sera initialisé avec la base de données
auth_service = AuthService()

async def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_presence_db)
):
    """Get current authenticated admin"""
    # Réinitialiser le service avec la base de données actuelle
    global auth_service
    if not auth_service.config_manager:
        auth_service.config_manager = get_config_manager(db)
        auth_service.secret_key = auth_service.config_manager.get_value('system', 'jwt_secret_key', 'unigom_default_secret_2024')
        auth_service.algorithm = auth_service.config_manager.get_value('system', 'jwt_algorithm', 'HS256')
        auth_service.expire_minutes = auth_service.config_manager.get_value('system', 'jwt_expire_minutes', 1440)
    
    # Verify token
    payload = auth_service.verify_token(credentials.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get admin from database
    admin = db.query(Admin).filter(Admin.username == username).first()
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin account is inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return admin

# Export the function for use in routes
__all__ = ['AuthService', 'auth_service', 'get_current_admin']
