#!/usr/bin/env python3
"""
DÉMARRAGE MANUEL DU SERVICE D'ABSENCES
Pour tester le service corrigé
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.absence_service_final import start_ultra_absence_monitor

async def main():
    print('🚀 DÉMARRAGE MANUEL DU SERVICE D\'ABSENCES')
    print('=' * 50)
    print('Le service va maintenant marquer les absences automatiquement')
    print('Appuyez sur Ctrl+C pour arrêter')
    print()
    
    try:
        await start_ultra_absence_monitor()
    except KeyboardInterrupt:
        print('\n🛑 Service arrêté par l\'utilisateur')

if __name__ == '__main__':
    asyncio.run(main())
