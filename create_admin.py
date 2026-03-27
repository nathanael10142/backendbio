#!/usr/bin/env python3
"""
Script pour créer un administrateur UNIGOM
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.database import engine_presence, SessionPresence
from app.models.presence import Admin
from app.api.auth import auth_service

def create_admin_user():
    """Créer un utilisateur administrateur"""
    
    # Email et mot de passe
    email = "nathanaelbatera@gmail.com"
    password = "nathanael1209ba"
    
    # Extraire le username de l'email (avant le @)
    username = email.split('@')[0]
    
    print(f"Création de l'administrateur : {username}")
    print(f"Email : {email}")
    print("-" * 50)
    
    # Créer la table si elle n'existe pas
    from app.models.presence import BasePresence
    BasePresence.metadata.create_all(bind=engine_presence)
    
    # Créer une session
    db: Session = SessionPresence()
    
    try:
        # Vérifier si l'admin existe déjà
        existing_admin = db.query(Admin).filter(Admin.username == username).first()
        if existing_admin:
            print(f"⚠️  L'administrateur '{username}' existe déjà!")
            print(f"   ID: {existing_admin.id}")
            print(f"   Actif: {existing_admin.is_active}")
            print(f"   Créé le: {existing_admin.created_at}")
            return
        
        # Hasher le mot de passe
        hashed_password = auth_service.get_password_hash(password)
        
        # Créer le nouvel admin
        new_admin = Admin(
            username=username,
            hashed_password=hashed_password,
            is_active=True,
            failed_attempts=0
        )
        
        # Sauvegarder dans la base de données
        db.add(new_admin)
        db.commit()
        db.refresh(new_admin)
        
        print("✅ Administrateur créé avec succès!")
        print(f"   ID: {new_admin.id}")
        print(f"   Username: {new_admin.username}")
        print(f"   Actif: {new_admin.is_active}")
        print(f"   Créé le: {new_admin.created_at}")
        print()
        print("🔐 Identifiants de connexion:")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print()
        print("🌐 URL de connexion: http://localhost:3000/auth/sign-in")
        
    except Exception as e:
        print(f"❌ Erreur lors de la création: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()
