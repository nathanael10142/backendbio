#!/usr/bin/env python3
"""
Créer les agents 00000001 à 00000005 dans la base de données production
"""

import sys
import os
from datetime import datetime
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionPresence, SessionProduction
from app.models.presence import Employee
from app.models.production import Agent

def create_production_agents():
    """Créer les agents dans la base production"""
    
    print("🔧 Création des agents 00000001-00000005 dans la base production...")
    
    # Récupérer les employés depuis la base presence
    db_presence = SessionPresence()
    employees_data = []
    
    try:
        for i in range(1, 6):
            biometric_id = f"{i:08d}"
            employee = db_presence.query(Employee).filter(
                Employee.biometric_id == biometric_id
            ).first()
            
            if employee:
                employees_data.append({
                    'biometric_id': employee.biometric_id,
                    'name': employee.name,
                    'department': employee.department,
                    'position': employee.position,
                    'email': employee.email,
                    'phone': employee.phone
                })
                print(f"✅ Employé trouvé: {employee.name} ({employee.biometric_id})")
            else:
                print(f"❌ Employé non trouvé: {biometric_id}")
                
    except Exception as e:
        print(f"❌ Erreur lecture presence: {e}")
    finally:
        db_presence.close()
    
    # Créer les agents dans la base production
    db_production = SessionProduction()
    try:
        for emp_data in employees_data:
            # Vérifier si l'agent existe déjà
            existing_agent = db_production.query(Agent).filter(
                Agent.matricule == emp_data['biometric_id']
            ).first()
            
            if existing_agent:
                print(f"⚠️ Agent existe déjà: {existing_agent.nom} ({existing_agent.matricule})")
                continue
            
            # Créer le nouvel agent
            name_parts = emp_data['name'].split()
            nom = name_parts[0] if len(name_parts) > 0 else emp_data['name']
            postnom = name_parts[1] if len(name_parts) > 1 else ""
            prenom = name_parts[2] if len(name_parts) > 2 else ""
            
            new_agent = Agent(
                id=f"agent-{emp_data['biometric_id']}",
                matricule=emp_data['biometric_id'],
                nom=nom,
                postnom=postnom,
                prenom=prenom,
                sexe='M',
                dateNaissance=datetime(1990, 1, 1),
                lieuNaissance="KINYUMBA",
                nationalite='Congolaise',
                provinceOrigine='Nord-Kivu',
                villeResidence='KINYUMBA',
                adresseComplete='Address UNIGOM',
                telephone=emp_data['phone'],
                email=emp_data['email'],
                etatCivil='célibataire',
                posteId=1,
                gradeId=1,
                categorieId=1,
                affectationId=1,
                situationAdministrative='permanent',
                typeAgent='temps plein',
                numeroActeEngagement=f"UNIGOM-{emp_data['biometric_id']}",
                situationFamiliale=0,
                domaineEtude=emp_data['department'],
                domaineRecherche=emp_data['position'],
                isConfirmed='valider',
                statut='actif',
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            db_production.add(new_agent)
            print(f"✅ Agent créé: {new_agent.nom} ({new_agent.matricule})")
        
        db_production.commit()
        print(f"\n🎯 {len(employees_data)} agents créés avec succès !")
        
    except Exception as e:
        print(f"❌ Erreur création agents: {e}")
        db_production.rollback()
    finally:
        db_production.close()

if __name__ == "__main__":
    create_production_agents()
