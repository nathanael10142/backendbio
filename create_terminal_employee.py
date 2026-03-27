#!/usr/bin/env python3
"""
Créer un employé avec l'ID biométrique 22859516 trouvé dans le terminal
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionPresence, SessionProduction
from app.models.presence import Employee
from app.models.production import Agent

def create_terminal_employee():
    """Créer un employé avec l'ID du terminal"""
    
    print("🔧 Création employé pour terminal biométrique...")
    print("   ID trouvé dans les logs: 22859516")
    
    # Base de données presence
    db_presence = SessionPresence()
    try:
        # Vérifier si l'employé existe déjà
        existing_employee = db_presence.query(Employee).filter(
            Employee.biometric_id == '22859516'
        ).first()
        
        if existing_employee:
            print(f"✅ Employé existe déjà: {existing_employee.name} ({existing_employee.biometric_id})")
        else:
            # Créer le nouvel employé
            new_employee = Employee(
                name="Terminal Test User",
                department="IT",
                position="Test Engineer",
                biometric_id="22859516",
                email="terminal.test@unigom.com",
                phone="+243000000000",
                is_active=True
            )
            
            db_presence.add(new_employee)
            db_presence.commit()
            print(f"✅ Employé créé: {new_employee.name} ({new_employee.biometric_id})")
            
    except Exception as e:
        print(f"❌ Erreur création employé presence: {e}")
        db_presence.rollback()
    finally:
        db_presence.close()
    
    # Base de données production
    db_production = SessionProduction()
    try:
        # Vérifier si l'agent existe déjà
        existing_agent = db_production.query(Agent).filter(
            Agent.matricule == '22859516'
        ).first()
        
        if existing_agent:
            print(f"✅ Agent existe déjà: {existing_agent.nom} ({existing_agent.matricule})")
        else:
            # Créer le nouvel agent
            new_agent = Agent(
                id="terminal-agent-22859516",
                matricule="22859516",
                nom="Terminal",
                postnom="Test",
                prenom="User",
                sexe='M',
                dateNaissance="1990-01-01",
                lieuNaissance="KINYUMBA",
                nationalite='Congolaise',
                provinceOrigine='Nord-Kivu',
                villeResidence='KINYUMBA',
                adresseComplete='Test Address',
                telephone='+243000000000',
                email='terminal.test@unigom.com',
                etatCivil='célibataire',
                posteId=1,
                gradeId=1,
                categorieId=1,
                affectationId=1,
                situationAdministrative='permanent',
                typeAgent='temps plein',
                numeroActeEngagement='TERM-22859516',
                situationFamiliale=0,
                domaineEtude='Informatique',
                domaineRecherche='Biometrie',
                isConfirmed='valider',
                statut='actif',
                created_at="2026-03-15 13:00:00",
                updated_at="2026-03-15 13:00:00"
            )
            
            db_production.add(new_agent)
            db_production.commit()
            print(f"✅ Agent créé: {new_agent.nom} {new_agent.postnom} ({new_agent.matricule})")
            
    except Exception as e:
        print(f"❌ Erreur création agent production: {e}")
        db_production.rollback()
    finally:
        db_production.close()
    
    print("\n🎯 Employé terminal créé avec succès !")
    print("   ID Biométrique: 22859516")
    print("   Le terminal devrait maintenant être reconnu")

if __name__ == "__main__":
    create_terminal_employee()
