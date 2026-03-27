from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBasic
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_presence_db, get_production_db
from app.models.presence import Admin
from app.models.production import Employee
from app.api.auth import auth_service, get_current_admin
from app.services.absence_service_final import ultra_absence_service

router = APIRouter(prefix="/auth", tags=["authentication"])
security = HTTPBasic()

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    admin_info: dict

class AdminResponse(BaseModel):
    id: int
    username: str
    is_active: bool
    last_login: datetime = None
    failed_attempts: int

# Endpoint temporaire pour créer un admin (à supprimer en production)
@router.post("/create-admin")
async def create_admin(username: str, password: str, db: Session = Depends(get_presence_db)):
    """Créer un administrateur (endpoint temporaire pour développement)"""
    
    # Vérifier si l'admin existe déjà
    existing_admin = db.query(Admin).filter(Admin.username == username).first()
    if existing_admin:
        return {"message": f"Admin '{username}' existe déjà", "admin_id": existing_admin.id}
    
    # Créer le nouvel admin
    hashed_password = auth_service.get_password_hash(password)
    new_admin = Admin(
        username=username,
        hashed_password=hashed_password,
        is_active=True,
        failed_attempts=0
    )
    
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    
    return {
        "message": "Admin créé avec succès",
        "admin_id": new_admin.id,
        "username": new_admin.username
    }

@router.post("/login", response_model=LoginResponse)
async def login(login_data: LoginRequest, db_presence: Session = Depends(get_presence_db), db_production: Session = Depends(get_production_db)):
    """Employee/Admin login endpoint - tries employee first, then admin"""
    
    # First try to authenticate as employee (production database)
    employee = auth_service.authenticate_employee(db_production, login_data.username, login_data.password)
    
    if employee:
        # Create access token for employee
        access_token = auth_service.create_access_token(
            data={"sub": employee.email, "employee_id": employee.id, "user_type": "employee"}
        )
        
        # Prepare employee info
        employee_info = {
            "id": employee.id,
            "username": employee.email,
            "name": employee.name,  # Le nom complet à afficher sur le dashboard
            "position": employee.position,  # Le grade ou la fonction
            "department": employee.department,
            "is_active": employee.is_active == 1,
            "user_type": "employee",
            "biometric_id": employee.biometric_id  # La clé de jointure
        }
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            admin_info=employee_info
        )
    
    # If employee authentication fails, try admin authentication (fallback)
    admin = auth_service.authenticate_admin(db_presence, login_data.username, login_data.password)
    
    if admin:
        # Create access token for admin
        access_token = auth_service.create_access_token(
            data={"sub": admin.username, "admin_id": admin.id, "user_type": "admin"}
        )
        
        # Prepare admin info
        admin_info = {
            "id": admin.id,
            "username": admin.username,
            "is_active": admin.is_active,
            "last_login": admin.last_login.isoformat() if admin.last_login else None,
            "failed_attempts": admin.failed_attempts,
            "user_type": "admin"
        }
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            admin_info=admin_info
        )
    
    # If both fail, return error
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password",
        headers={"WWW-Authenticate": "Bearer"},
    )

@router.get("/me", response_model=AdminResponse)
async def get_current_admin_info(current_admin: Admin = Depends(get_current_admin)):
    """Get current admin information"""
    return AdminResponse(
        id=current_admin.id,
        username=current_admin.username,
        is_active=current_admin.is_active,
        last_login=current_admin.last_login,
        failed_attempts=current_admin.failed_attempts
    )

@router.post("/logout")
async def logout():
    """Logout endpoint (token invalidation handled client-side)"""
    return {"message": "Successfully logged out"}

@router.post("/change-password")
async def change_password(
    old_password: str,
    new_password: str,
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_presence_db)
):
    """Change admin password"""
    
    # Verify old password
    if not auth_service.verify_password(old_password, current_admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid old password"
        )
    
    # Update password
    current_admin.hashed_password = auth_service.get_password_hash(new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}

