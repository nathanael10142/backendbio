#!/usr/bin/env python3
"""
Script pour créer des employés de test avec IDs biométriques
UNIGOM Biométrie - Campus de KINYUMBA
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionProduction
from app.models.presence import Employee
from datetime import datetime

def create_test_employees():
    """Créer 5 employés de test avec IDs biométriques"""
    
    employees_data = [
        {
            'name': 'Jean Mukendi',
            'department': 'Informatique',
            'position': 'Développeur Senior',
            'email': 'jean.mukendi@unigom.edu',
            'phone': '+243 812 345 678',
            'biometric_id': '00000001',
            'is_active': True
        },
        {
            'name': 'Marie Kabeya',
            'department': 'Ressources Humaines',
            'position': 'Gestionnaire du Personnel',
            'email': 'marie.kabeya@unigom.edu',
            'phone': '+243 823 456 789',
            'biometric_id': '00000002',
            'is_active': True
        },
        {
            'name': 'Pierre Mwenze',
            'department': 'Finance',
            'position': 'Comptable Principal',
            'email': 'pierre.mwenze@unigom.edu',
            'phone': '+243 834 567 890',
            'biometric_id': '00000003',
            'is_active': True
        },
        {
            'name': 'Sophie Ntumba',
            'department': 'Administration',
            'position': 'Assistante Administrative',
            'email': 'sophie.ntumba@unigom.edu',
            'phone': '+243 845 678 901',
            'biometric_id': '00000004',
            'is_active': True
        },
        {
            'name': 'Antoine Kalonji',
            'department': 'Sécurité',
            'position': 'Agent de Sécurité',
            'email': 'antoine.kalonji@unigom.edu',
            'phone': '+243 856 789 012',
            'biometric_id': '00000005',
            'is_active': True
        }
    ]
    
    db = SessionProduction()
    try:
        created_count = 0
        updated_count = 0
        
        for emp_data in employees_data:
            # Vérifier si l'employé existe déjà
            existing_employee = db.query(Employee).filter(
                Employee.biometric_id == emp_data['biometric_id']
            ).first()
            
            if existing_employee:
                # Mettre à jour l'employé existant
                for key, value in emp_data.items():
                    if hasattr(existing_employee, key):
                        setattr(existing_employee, key, value)
                existing_employee.updated_at = datetime.now()
                updated_count += 1
                print(f"✅ Employé mis à jour: {emp_data['name']} ({emp_data['biometric_id']})")
            else:
                # Créer nouvel employé
                employee = Employee(**emp_data)
                employee.created_at = datetime.now()
                employee.updated_at = datetime.now()
                db.add(employee)
                created_count += 1
                print(f"🆕 Nouvel employé créé: {emp_data['name']} ({emp_data['biometric_id']})")
        
        # Sauvegarder les changements
        db.commit()
        
        print(f"\n📊 RÉSUMÉ:")
        print(f"   • Employés créés: {created_count}")
        print(f"   • Employés mis à jour: {updated_count}")
        print(f"   • Total traités: {created_count + updated_count}")
        
        # Afficher tous les employés
        print(f"\n👥 LISTE DES EMPLOYÉS:")
        all_employees = db.query(Employee).filter(
            Employee.biometric_id.in_([emp['biometric_id'] for emp in employees_data])
        ).all()
        
        for emp in all_employees:
            print(f"   • {emp.biometric_id} - {emp.name} | {emp.department}")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Création des employés de test pour UNIGOM Biométrie...")
    print("=" * 60)
    create_test_employees()
    print("=" * 60)
    print("✅ Opération terminée!")
