#!/usr/bin/env python3
"""
Script pour désactiver temporairement le service d'absence automatique
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def disable_absence_service():
    """Désactiver le service d'absence en commentaire dans main.py"""
    
    main_file = os.path.join(os.path.dirname(__file__), 'app', 'main.py')
    
    try:
        with open(main_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Commenter la ligne qui démarre le service d'absence
        if 'UltraAbsenceService' in content and 'start_ultra_monitor' in content:
            content = content.replace(
                '@app.on_event("startup")\nasync def start_absence_service():\n    """Démarrer le service d\'absence automatique"""\n    absence_service = UltraAbsenceService()\n    asyncio.create_task(absence_service.start_ultra_monitor())',
                '# @app.on_event("startup")\n# async def start_absence_service():\n#     """Démarrer le service d\'absence automatique"""\n#     absence_service = UltraAbsenceService()\n#     asyncio.create_task(absence_service.start_ultra_monitor())'
            )
            
            with open(main_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ Service d'absence désactivé temporairement")
            print("   Redémarrez le serveur pour appliquer les changements")
        else:
            print("ℹ️ Service d'absence non trouvé ou déjà désactivé")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    print("🔧 Désactivation du service d'absence automatique...")
    disable_absence_service()
