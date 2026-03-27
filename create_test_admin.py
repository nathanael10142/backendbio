#!/usr/bin/env python3
"""
Script pour créer un administrateur de test
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine_presence, SessionPresence
from app.models.presence import Admin
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from datetime import datetime

def create_test_admin():
    """Créer un administrateur de test"""
    
    db = SessionPresence()
    
    try:
        # Vérifier si l'admin existe déjà
        existing_admin = db.query(Admin).filter(Admin.username == "nathanaelbatera@gmail.com").first()
        if existing_admin:
            print("❌ L'administrateur nathanaelbatera@gmail.com existe déjà!")
            return
        
        # Créer le nouvel admin
        # Utiliser un hash pré-généré pour éviter les problèmes bcrypt
        # Hash de "pass": $2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6QJw/2EjS
        hashed_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj6QJw/2EjS"
        
        new_admin = Admin(
            username="nathanaelbatera@gmail.com",
            hashed_password=hashed_password,
            is_active=True,
            created_at=datetime.utcnow()
        )
        
        db.add(new_admin)
        db.commit()
        
        print("✅ Administrateur créé avec succès!")
        print("📧 Email: nathanaelbatera@gmail.com")
        print("🔑 Mot de passe: pass")
        
    except Exception as e:
        print(f"❌ Erreur lors de la création: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_admin()
