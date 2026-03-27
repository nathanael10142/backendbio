#!/usr/bin/env python3
"""
Script pour créer les tables de la base de données
"""

import hashlib
from datetime import datetime
from app.database import engine_presence, engine_production, BasePresence, BaseProduction
from app.models.presence import Employee, Admin
from app.models.production import Agent, Attendance, RejectedLog

def simple_hash(password: str) -> str:
    """Hash simple avec SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_tables():
    """Créer toutes les tables dans la base de données"""
    print("🔧 Création des tables de la base de données...")
    
    # Créer les tables presence
    Admin.metadata.create_all(bind=engine_presence)
    Employee.metadata.create_all(bind=engine_presence)
    print("✅ Tables 'presence' créées!")
    
    # Créer les tables production
    Agent.metadata.create_all(bind=engine_production)
    Attendance.metadata.create_all(bind=engine_production)
    RejectedLog.metadata.create_all(bind=engine_production)
    print("✅ Tables 'production' créées!")
    
    print("✅ Toutes les tables créées avec succès!")
    
    # Vérifier si l'admin existe déjà
    from app.database import SessionPresence
    db = SessionPresence()
    
    try:
        existing_admin = db.query(Admin).filter(Admin.username == 'nathanaelbatera').first()
        if existing_admin:
            print("👤 L'administrateur existe déjà")
        else:
            # Créer l'admin par défaut
            hashed_password = simple_hash("nathanael1209ba")
            
            admin = Admin(
                username='nathanaelbatera',
                hashed_password=hashed_password,
                is_active=True,
                failed_attempts=0,
                created_at=datetime.now(),
                last_login=datetime.now()
            )
            
            db.add(admin)
            db.commit()
            print("👤 Administrateur créé avec succès!")
            print("   Username: nathanaelbatera")
            print("   Password: nathanael1209ba")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_tables()
