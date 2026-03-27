#!/usr/bin/env python3
"""
Tester l'API dashboard directement
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import get_production_db, get_presence_db
from app.api.routes.dashboard import get_dashboard_stats
from app.models.presence import Admin

import asyncio

def test_dashboard_api():
    """Tester l'API dashboard"""
    
    print("🔧 Test de l'API dashboard...")
    
    async def run_test():
        try:
            # Créer un admin factice pour le test
            admin = Admin(
                id=1,
                username="test",
                hashed_password="test",
                is_active=True,
                created_at="2026-03-15"
            )
            
            # Récupérer les bases de données
            prod_db = next(get_production_db())
            presence_db = next(get_presence_db())
            
            # Appeler l'API
            result = await get_dashboard_stats(admin, prod_db, presence_db)
            
            print(f"\n📊 RÉSULTAT DE L'API:")
            print(f"   Total Employés: {result.total_employees}")
            print(f"   Présents: {result.present_today}")
            print(f"   Absents: {result.absent_today}")
            print(f"   Retards: {result.late_today}")
            print(f"   Checkouts en attente: {result.pending_checkouts}")
            print(f"   Logs rejetés: {result.rejected_logs_today}")
            
            prod_db.close()
            presence_db.close()
            
        except Exception as e:
            print(f"❌ Erreur test API: {e}")
            import traceback
            traceback.print_exc()
    
    asyncio.run(run_test())
    print("\n🎯 Test API terminé !")

if __name__ == "__main__":
    test_dashboard_api()
