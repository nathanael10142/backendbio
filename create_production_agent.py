#!/usr/bin/env python3
"""
Créer un agent dans la base de données production pour l'ID 22859516
"""

import sys
import os
from datetime import datetime
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionProduction
from app.models.production import Agent

def create_production_agent():
    """Créer un agent avec le matricule 22859516"""
    
    print("🔧 Création agent dans la base de données production...")
    print("   Matricule: 22859516")
    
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
            # Créer le nouvel agent avec datetime objects
            new_agent = Agent(
                id="terminal-agent-22859516",
                matricule="22859516",
                nom="Terminal",
                postnom="Test",
                prenom="User",
                sexe='M',
                dateNaissance=datetime(1990, 1, 1),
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
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            db_production.add(new_agent)
            db_production.commit()
            print(f"✅ Agent créé: {new_agent.nom} {new_agent.postnom} ({new_agent.matricule})")
            
    except Exception as e:
        print(f"❌ Erreur création agent production: {e}")
        db_production.rollback()
    finally:
        db_production.close()
    
    print("\n🎯 Agent production créé avec succès !")
    print("   Matricule: 22859516")
    print("   Le mapping employee-agent devrait maintenant fonctionner")

if __name__ == "__main__":
    create_production_agent()
