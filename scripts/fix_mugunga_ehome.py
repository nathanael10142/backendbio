#!/usr/bin/env python3
"""
Script pour corriger les champs EHOME du terminal mugunga
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import get_presence_db
from app.models.biometric import BiometricTerminal

def fix_mugunga_ehome():
    """Corriger les champs EHOME du terminal mugunga"""
    try:
        db = next(get_presence_db())
        
        # Récupérer le terminal mugunga
        mugunga = db.query(BiometricTerminal).filter(BiometricTerminal.id == 'mugunga').first()
        
        if not mugunga:
            print("❌ Terminal 'mugunga' non trouvé dans la base de données")
            return False
        
        print("🔧 Correction des champs EHOME pour mugunga:")
        print(f"   Avant - Port EHOME: {mugunga.ehome_port}")
        print(f"   Avant - Serveur EHOME: {mugunga.ehome_server_ip}")
        print(f"   Avant - Compte: {mugunga.ehome_device_account}")
        print(f"   Avant - Clé: {'Définie' if mugunga.ehome_key else 'Non définie'}")
        
        # Mettre à jour les champs EHOME avec les valeurs de la base de données
        mugunga.ehome_port = 7660
        mugunga.ehome_server_ip = '192.168.1.77'  # Nouvelle adresse réseau
        mugunga.ehome_device_account = 'Unigom'
        mugunga.ehome_key = 'Unigom2026'
        
        # Mettre à jour aussi le port TCP pour éviter les conflits
        mugunga.port = 80  # Port TCP standard
        
        # Mettre à jour la configuration JSON si nécessaire
        if not mugunga.config:
            mugunga.config = {}
        elif isinstance(mugunga.config, str):
            import json
            mugunga.config = json.loads(mugunga.config)
        
        mugunga.config['campus'] = 'KINYUMBA'
        mugunga.config['device_sends_local_time'] = True
        mugunga.config['max_failed_attempts'] = 5
        mugunga.config['lockout_minutes'] = 15
        
        db.commit()
        
        print(f"\n✅ Après - Port EHOME: {mugunga.ehome_port}")
        print(f"   Après - Serveur EHOME: {mugunga.ehome_server_ip}")
        print(f"   Après - Compte: {mugunga.ehome_device_account}")
        print(f"   Après - Clé: {'Définie' if mugunga.ehome_key else 'Non définie'}")
        print(f"   Après - Port TCP: {mugunga.port}")
        print(f"   Après - Campus: {mugunga.config.get('campus')}")
        
        db.close()
        print("\n🎉 Terminal mugunga mis à jour avec succès!")
        print("\n📋 Instructions:")
        print("1. Redémarrer le backend")
        print("2. Ouvrir la page des paramètres")
        print("3. Cliquer sur 'Modifier' pour mugunga")
        print("4. Vérifier que tous les champs EHOME sont remplis")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la mise à jour: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = fix_mugunga_ehome()
    sys.exit(0 if success else 1)
