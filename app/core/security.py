"""
UNIGOM Biométrie - Module de Sécurité
Gestion de l'authentification et de la sécurité
"""

from typing import Optional, Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging

from app.database import SessionProduction
from app.models.settings import SystemSetting

logger = logging.getLogger(__name__)

# Configuration JWT
SECRET_KEY = "votre-secret-key-tres-securise-a-changer"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Schémas
class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[str] = None
    role: Optional[str] = None

class User(BaseModel):
    id: str
    username: str
    email: Optional[str] = None
    role: str

# Security bearer
security = HTTPBearer()

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Créer un token d'accès JWT"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Vérifier un token JWT"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

def get_current_user(token: str = Depends(security), db: Session = Depends(SessionProduction)) -> User:
    """Récupérer l'utilisateur courant depuis le token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = verify_token(token.credentials)
        if payload is None:
            raise credentials_exception
        
        username: str = payload.get("sub", "")
        user_id: str = payload.get("user_id", "")
        
        # Récupérer depuis la base de données
        user = db.query(SystemSetting).filter_by(
            category="security",
            key_name="current_user"
        ).first()
        
        if user and user.value:
            # Parser les données utilisateur depuis JSON
            import json
            try:
                user_data = json.loads(user.value)
                return User(
                    id=user_id,
                    username=user_data.get("username", username),
                    email=user_data.get("email"),
                    role=user_data.get("role", "user")
                )
            except (json.JSONDecodeError, TypeError):
                logger.warning(f"Invalid user data in database: {user.value}")
                return User(id=user_id, username=username, role="user")
        
        return User(id=user_id, username=username, role="user")
        
    except JWTError as e:
        logger.error(f"JWT error: {e}")
        raise credentials_exception

def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Authentifier un utilisateur depuis la base de données"""
    try:
        # Récupérer depuis system_settings
        user_setting = db.query(SystemSetting).filter_by(
            category="security",
            key_name=f"user_{username}"
        ).first()
        
        if not user_setting or not user_setting.value:
            return None
        
        import json
        user_data = json.loads(user_setting.value)
        
        # Vérification simple du mot de passe (à améliorer avec bcrypt)
        if user_data.get("password") == password:
            return User(
                id=user_data.get("id", username),
                username=user_data.get("username", username),
                email=user_data.get("email"),
                role=user_data.get("role", "user")
            )
        
        return None
        
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        return None

# Fonctions utilitaires
def get_password_hash(password: str) -> str:
    """Hasher un mot de passe (implémentation simple)"""
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifier un mot de passe"""
    import hashlib
    return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password
